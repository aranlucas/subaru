import { openDB } from 'idb'
import { initialBook, includeOwnerUpdates } from './seed'
export { emptyBook, initialBook, includeOwnerUpdates } from './seed'
import { actions, conditions, partIds } from './catalog'
import { today, validDay, type Book, type Entry, type Report } from './maintenance'
import { finishes } from './finish'
import { MAX_REPORT_BYTES } from './carfax'
import { publicBook, checkPublicBook, type RemoteState } from './publicBook'

const key = 'forester'
const connect = () =>
  openDB('forester-roadbook', 1, {
    upgrade(db) {
      db.createObjectStore('records')
    },
  })
async function readBrowserBook(): Promise<{ book: Book; version: number }> {
  const db = await connect()
  try {
    const saved = await db.get('records', key)
    if (!saved) return { book: initialBook(), version: 0 }
    return { book: includeOwnerUpdates(saved.book), version: saved.version }
  } finally {
    db.close()
  }
}
async function saveBrowserBook(book: Book, version: number) {
  const db = await connect()
  try {
    const tx = db.transaction('records', 'readwrite')
    const saved = await tx.store.get(key)
    if ((saved?.version ?? 0) !== version)
      throw new Error('This log changed in another tab. Reload to see the latest records before saving.')
    await tx.store.put({ version: version + 1, book }, key)
    await tx.done
    return version + 1
  } finally {
    db.close()
  }
}

export type Backend = 'browser' | 'local' | 'cloud'
export type LogState = { book: Book; version: number; backend: Backend; owner: boolean }
type Attachments = { reports: Report[]; links: Record<string, { reportId: string; page?: number }> }
const reportKey = 'local-attachments'

export async function api<T>(path: string, body?: unknown, method = body ? 'POST' : 'GET'): Promise<T> {
  const res = await fetch('/api/' + path, {
    method,
    cache: 'no-store',
    credentials: 'same-origin',
    ...(body ? { headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) } : {}),
  })
  if (!res.headers.get('content-type')?.includes('application/json')) {
    throw new Error('The service database is unavailable. Reload to reconnect.')
  }
  const data = await res.json()
  if (!res.ok) throw new Error(data?.error || 'The service database did not accept the request.')
  return data
}
async function getAttachments(): Promise<Attachments | undefined> {
  const db = await connect()
  try {
    return await db.get('records', reportKey)
  } finally {
    db.close()
  }
}
function documents(book: Book): Attachments {
  const links: Attachments['links'] = {}
  for (const e of book.entries)
    if (e.reportId && e.reportId !== 'car-care') links[e.id] = { reportId: e.reportId, page: e.page }
  return { reports: book.reports.filter((f) => f.id !== 'car-care'), links }
}

export async function readBook(): Promise<LogState> {
  const fromBrowser = async (): Promise<LogState> => ({
    ...(await readBrowserBook()),
    backend: 'browser',
    owner: true,
  })
  if (import.meta.env.MODE === 'browser') return fromBrowser()
  let remote: RemoteState & { local: boolean }
  try {
    remote = await api<typeof remote>('book')
  } catch (e) {
    if (import.meta.env.DEV) return fromBrowser()
    throw e
  }
  // Uploaded originals and their display names never pass through the API.
  const files = remote.owner ? await getAttachments().catch(() => undefined) : undefined
  const entries = remote.entries.map((e) => (files?.links[e.id] ? { ...e, ...files.links[e.id] } : e))
  const included = entries.some((e) => e.reportId === 'car-care') ? initialBook().reports : []
  return {
    book: {
      settings: { ...remote.settings, seedRevision: 1 },
      entries,
      reports: [...(files?.reports ?? []), ...included],
    },
    backend: remote.local ? 'local' : 'cloud',
    version: remote.version,
    owner: remote.owner,
  }
}

export async function saveBook(book: Book, current: LogState) {
  const { backend, version, owner } = current
  if (backend === 'browser') return saveBrowserBook(book, version)
  if (!owner) throw new Error('Enable owner editing in Settings to update the service log.')
  const clean = publicBook(book)
  checkPublicBook(clean)
  const files = documents(book)
  const changed =
    book.reports !== current.book.reports ||
    JSON.stringify(files.links) !== JSON.stringify(documents(current.book).links)
  // Write local files first so a quota error cannot leave a visit without
  // its source. If the network write conflicts, retain the prior links.
  const db = changed ? await connect() : undefined
  const pendingKey = changed ? 'pending-' + crypto.randomUUID() : ''
  try {
    if (db) await db.put('records', files, pendingKey)
    const next = await api<{ version: number }>('book', { version, ...clean }, 'PUT')
    if (db) {
      const tx = db.transaction('records', 'readwrite')
      await tx.store.put(files, reportKey)
      await tx.store.delete(pendingKey)
      await tx.done
    }
    return next.version
  } finally {
    if (db) {
      await db.delete('records', pendingKey).catch(() => {})
      db.close()
    }
  }
}

export async function authenticate(file?: File) {
  if (file) {
    if (file.size > 100) throw new Error('Choose the small .roadbook owner key file.')
    const key = (await file.text()).trim()
    if (!/^[a-f0-9]{64}$/.test(key)) throw new Error('Choose the .roadbook owner key file.')
    await api('login', { key })
  } else await api('logout', {})
  return readBook()
}

export function download(blob: Blob, name: string) {
  const target = document.createElement('a')
  const url = URL.createObjectURL(blob)
  target.href = url
  target.download = name
  target.click()
  setTimeout(() => URL.revokeObjectURL(url), 60000)
}
const maxBytes = 240 * 1024 * 1024
const encodeExtension = (f: Blob) => (f.type === 'application/pdf' ? 'pdf' : 'txt')
const fileKey = (r: Report) => 'reports/' + r.id + '.' + encodeExtension(r.file)
export async function makeBackup(book: Book) {
  const { zipSync, strToU8 } = await import('fflate')
  const reports = book.reports.map((r) => ({
    id: r.id,
    name: r.name,
    imported: r.imported,
    type: encodeExtension(r.file),
  }))
  const info = { format: 'roadbook-1', settings: book.settings, entries: book.entries, reports }
  const files: Record<string, Uint8Array> = { 'roadbook.json': strToU8(JSON.stringify(info, null, 2)) }
  let size = files['roadbook.json'].length
  for (const report of book.reports) {
    size += report.file.size
    if (size > maxBytes)
      throw new Error('This archive would exceed 240 MB. Download and remove older attachments first.')
    files[fileKey(report)] = new Uint8Array(await report.file.arrayBuffer())
  }
  return new Blob([new Uint8Array(zipSync(files, { level: 0 }))], { type: 'application/zip' })
}

function isDashboard(d: NonNullable<Book['settings']['dashboard']>) {
  return (
    d &&
    validDate(d.asOf) &&
    typeof d.tireName === 'string' &&
    typeof d.tireSize === 'string' &&
    [d.tradeIn, d.recalls, d.brakeMonths, d.treadYears].every((v) => v === undefined || validMiles(v)) &&
    [d.recallDate, d.valueDate].every((v) => v === undefined || validDate(v)) &&
    (!d.registration || validDay(d.registration)) &&
    (!d.tread ||
      (Array.isArray(d.tread) &&
        d.tread.length === 4 &&
        d.tread.every((n) => n === null || (Number.isFinite(n) && n >= 0 && n <= 32))))
  )
}
const isId = (id: string) => typeof id === 'string' && /^[a-zA-Z0-9_-]{1,85}$/.test(id)
const validMiles = (v: unknown) =>
  v === null || (typeof v === 'number' && Number.isInteger(v) && v >= 0 && v < 10000000)
const validDate = (date: string) => typeof date === 'string' && validDay(date) && date <= today()
export function isEntry(e: Entry): boolean {
  return (
    e != null &&
    isId(e.id) &&
    validDate(e.date) &&
    validMiles(e.mileage) &&
    (e.cost === null || (Number.isFinite(e.cost) && e.cost >= 0 && e.cost < 10000000)) &&
    typeof e.shop === 'string' &&
    typeof e.notes === 'string' &&
    Array.isArray(e.work) &&
    e.work.every((w) => w && partIds.includes(w.part) && actions.includes(w.action)) &&
    (e.work.length > 0 || e.notes.trim().length > 0) &&
    new Set(e.work.map((w) => w.part)).size === e.work.length &&
    (e.reportId === undefined || isId(e.reportId)) &&
    (e.kind === undefined || e.kind === 'registration' || e.kind === 'service') &&
    (e.page === undefined || (Number.isInteger(e.page) && e.page > 0 && e.page <= 160))
  )
}

export async function restoreBackup(file: Blob): Promise<Book> {
  const { unzipSync, strFromU8 } = await import('fflate')
  if (file.size > maxBytes + 1024 * 1024) throw Error('Archive too large.')
  let sum = 0
  const files = unzipSync(new Uint8Array(await file.arrayBuffer()), {
    filter: (f) => {
      if (f.name !== 'roadbook.json' && !/^reports\/[a-zA-Z0-9_-]+\.(pdf|txt)$/.test(f.name))
        return false
      sum += f.originalSize
      if (sum > maxBytes || f.originalSize > MAX_REPORT_BYTES)
        throw new Error('The report archive is too large.')
      return true
    },
  })
  const invalid = () => new Error('Invalid Roadbook backup. Your saved log has not changed.')
  const raw = files['roadbook.json']
  if (!raw) throw invalid()
  const data = JSON.parse(strFromU8(raw))
  const settings: Book['settings'] = data?.settings
  if (
    data?.format !== 'roadbook-1' ||
    !settings ||
    !validMiles(settings.mileage) ||
    (settings.mileageDate !== undefined && !validDate(settings.mileageDate)) ||
    !(settings.startDate === '' || validDate(settings.startDate)) ||
    !Array.isArray(settings.use) ||
    !settings.use.every((c) => Object.hasOwn(conditions, c)) ||
    (settings.dashboard !== undefined && !isDashboard(settings.dashboard)) ||
    (settings.seedRevision !== undefined && !validMiles(settings.seedRevision)) ||
    (settings.rails !== undefined && typeof settings.rails !== 'boolean') ||
    (settings.wheelDesign !== undefined && !['Covers','Alloy'].includes(settings.wheelDesign)) ||
    !Object.hasOwn(finishes, settings.paint) ||
    typeof settings.lamps !== 'boolean' ||
    !Number.isFinite(settings.tint) ||
    settings.tint < 0 ||
    settings.tint > 100 ||
    !['Black', 'Graphite', 'Silver'].includes(settings.wheels) ||
    !Array.isArray(data.entries) ||
    !data.entries.every(isEntry) ||
    !Array.isArray(data.reports)
  )
    throw invalid()
  const reports: Report[] = data.reports.map((r: Report & { type: string }) => {
    if (
      !r ||
      !isId(r.id) ||
      typeof r.name !== 'string' ||
      !validDate(r.imported) ||
      !['pdf', 'txt'].includes(r.type)
    )
      throw invalid()
    const content = files['reports/' + r.id + '.' + r.type]
    if (!content) throw invalid()
    const file = new Blob([new Uint8Array(content)], {
      type: r.type === 'pdf' ? 'application/pdf' : 'text/plain',
    })
    return { id: r.id, name: r.name, imported: r.imported, file }
  })
  const ids = new Set(reports.map((r) => r.id))
  if (
    new Set(data.entries.map((e: Entry) => e.id)).size !== data.entries.length ||
    ids.size !== reports.length ||
    data.entries.some((e: Entry) => e.reportId && !ids.has(e.reportId))
  )
    throw invalid()
  return { entries: data.entries, settings, reports }
}
