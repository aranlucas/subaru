import { defaultAction, partInfo, partIds, type Action, type PartId, type Rule } from './catalog'
import {
  addMonths,
  currentMileage,
  forecast,
  mileage,
  number,
  shortDate,
  today,
  type Book,
  type Due,
  type Work,
} from './maintenance'

/** One priced or checked item. The schedule's lines follow the rows of the
 * booklet's chart on page 28, so related parts appear once, as a shop lists them. */
export type Job = { id: string; name: string; action: Rule['action']; parts: PartId[] }
type Line = Omit<Job, 'action'>
const lines: Line[] = [
  { id: 'oil', name: 'Engine oil and filter', parts: ['oil', 'oilFilter'] },
  { id: 'plugs', name: 'Spark plugs', parts: ['plugs'] },
  { id: 'brakeFluid', name: 'Brake fluid', parts: ['brakeFluid'] },
  { id: 'airFilter', name: 'Engine air filter', parts: ['airFilter'] },
  { id: 'cabinFilter', name: 'Cabin air filter', parts: ['cabinFilter'] },
  { id: 'fuelFilter', name: 'Fuel filter', parts: ['fuelFilter'] },
  { id: 'coolant', name: 'Engine coolant', parts: ['coolant'] },
  { id: 'tires', name: 'Tires', parts: ['tires'] },
  // The owner tracks a single brake reminder. Its record covers this line.
  { id: 'brakes', name: 'Brakes', parts: ['brakeCheck'] },
  { id: 'axles', name: 'Axle boots and joints', parts: ['axles'] },
  {
    id: 'suspension',
    name: 'Steering and suspension',
    parts: ['steering', 'struts', 'springs', 'controlArms'],
  },
  { id: 'belt', name: 'Drive belt', parts: ['belt'] },
  { id: 'bearing', name: 'Wheel bearings', parts: ['bearing'] },
  { id: 'diffs', name: 'Differential oil', parts: ['frontDiff', 'rearDiff'] },
  { id: 'cvt', name: 'CVT fluid', parts: ['cvt'] },
  { id: 'cooling', name: 'Cooling system and hoses', parts: ['radiator', 'hoses'] },
  { id: 'fuelLines', name: 'Fuel lines', parts: ['fuelLines'] },
]

const day = 86400000
const daysBetween = (from: string, to: string) => Math.round((Date.parse(to) - Date.parse(from)) / day)
const addDays = (date: string, count: number) =>
  new Date(Date.parse(date) + count * day).toISOString().slice(0, 10)

export type Pace = {
  reading: number | null
  readDate?: string
  /** Miles per day between dated readings from the last 18 months. */
  daily: number | null
  estimate: number | null
}
/** Expected miles in a year, rounded because it is an estimate. */
export const yearlyMiles = ({ daily }: Pace) =>
  daily === null ? null : Math.max(100, Math.round((daily * 365.25) / 100) * 100)
/** Project from recorded readings. An estimate dates a stop but never marks work as due. */
export function pace(book: Book, now = today()): Pace {
  const reading = currentMileage(book)
  const { mileage: entered, mileageDate } = book.settings
  const readings = [...book.entries, { mileage: entered, date: mileageDate ?? '' }]
    .filter(
      (e): e is { mileage: number; date: string } => e.mileage !== null && !!e.date && e.date <= now,
    )
    .sort((a, b) => a.date.localeCompare(b.date) || a.mileage - b.mileage)
  const latest = readings.at(-1)
  if (!latest) return { reading, daily: null, estimate: reading }
  const first = readings.find((e) => e.date >= addMonths(latest.date, -18))!
  const span = daysBetween(first.date, latest.date)
  const daily =
    span >= 30 && latest.mileage > first.mileage ? (latest.mileage - first.mileage) / span : null
  const projected = Math.round(latest.mileage + (daily ?? 0) * daysBetween(latest.date, now))
  return { reading, readDate: latest.date, daily, estimate: Math.max(reading ?? 0, projected) }
}

function mileageDate(miles: number, drive: Pace, now: string) {
  if (drive.estimate === null || drive.daily === null) return undefined
  const days = Math.ceil((miles - drive.estimate) / drive.daily)
  // Low use can put a stop decades away, where a projected date means nothing.
  return days > 3650 ? undefined : addDays(now, Math.max(0, days))
}

/** Every mileage at which the chart calls for a rule, within a range. The chart
 * repeats 120,000 miles later, including its single fuel-filter replacement. */
export function scheduledMiles(rule: Rule, after: number, until: number) {
  const step = rule.milestone ? 120000 : rule.miles
  const result: number[] = []
  for (let at = rule.first?.[0] ?? rule.miles; at <= until; at += step) if (at > after) result.push(at)
  return result
}

export type Status = 'due' | 'verify' | 'covered'
export type Item = Job & { status: Status; detail: string; due: Due }
export type Stop = { miles: number; date?: string; by?: string; reason?: string; items: Item[] }
export type Plan = { pace: Pace; stops: Stop[]; now: Item[]; unverified: Item[] }

const limits = (due: Due) =>
  [due.miles !== undefined && mileage(due.miles), due.date && shortDate(due.date)]
    .filter(Boolean)
    .join(' or ')

function itemAt(line: Line, dues: Due[], book: Book, miles: number, date?: string): Item {
  const rule = dues[0].rule!
  const unrecorded = dues.find((d) => d.label === 'Check history')
  // Work that has never come due yet has no reason to appear in the log.
  const first = !!unrecorded && !scheduledMiles(rule, 0, miles - 1).length
  const missing = first ? undefined : unrecorded
  const reached = (d: Due) =>
    d.label === 'Due' ||
    (d.miles !== undefined && d.miles <= miles) ||
    (!!d.date && !!date && d.date <= date)
  const due = missing ?? dues.find(reached) ?? dues[0]
  const status: Status = missing ? 'verify' : reached(due) ? 'due' : 'covered'
  const detail =
    status === 'verify'
      ? dues.some((d) => d.last && d.label !== 'Check history')
        ? 'Records cover only some of these parts. Look for receipts first.'
        : 'No ' +
          (rule.action === 'Replace' ? 'replacement' : 'check') +
          ' on record. Look for receipts first.'
      : due.label === 'Recorded'
        ? 'Replacement recorded ' + shortDate(due.lastChange!.date)
        : due.label === 'Due'
          ? 'Due now. Limit was ' + limits(due)
          : status === 'due'
            ? (first ? 'First due by ' : 'Due by ') + limits(due)
            : 'Not due until ' + limits(due)
  return { id: line.id, name: line.name, parts: line.parts, action: rule.action, status, detail, due }
}

export function maintenancePlan(book: Book, now = today(), count = 4): Plan {
  const drive = pace(book, now)
  // Stops start after the last actual reading. A projection could skip one.
  const from = drive.reading ?? 0
  const rows = lines.map((line) => ({ line, dues: line.parts.map((id) => forecast(id, book, now)) }))
  const groups = new Map<number, typeof rows>()
  const planned = new Map<string, number>()
  for (const row of rows) {
    for (const miles of scheduledMiles(row.dues[0].rule!, from, from + 60000))
      groups.set(miles, [...(groups.get(miles) ?? []), row])
  }
  const stops = [...groups.entries()]
    .sort(([a], [b]) => a - b)
    .slice(0, count)
    .map(([miles, group]): Stop => {
      const date = mileageDate(miles, drive, now)
      const items = group.map(({ line, dues }) => itemAt(line, dues, book, miles, date))
      // A later stop assumes that the earlier one happened.
      const fresh = items.filter((i) => i.status === 'due' && !planned.has(i.id))
      for (const item of items) {
        const before = planned.get(item.id)
        if (before !== undefined) {
          item.status = 'due'
          item.detail = 'Repeats after the ' + number(before) + '-mile service'
        }
        if (item.status !== 'covered') planned.set(item.id, miles)
      }
      const order: Status[] = ['due', 'verify', 'covered']
      items.sort((a, b) => order.indexOf(a.status) - order.indexOf(b.status))
      // Work can reach its own time or mileage limit before the chart's stop.
      let by = date
      let reason: string | undefined
      for (const item of fresh) {
        const { date: limit, miles: distance } = item.due
        for (const candidate of [
          limit,
          distance !== undefined ? mileageDate(distance, drive, now) : undefined,
        ])
          if (candidate && (!by || candidate < by)) {
            by = candidate < now ? now : candidate
            reason = item.name
          }
      }
      return { miles, date, by, reason, items }
    })
  const current = rows.map(({ line, dues }) => itemAt(line, dues, book, from, now))
  return {
    pace: drive,
    stops,
    now: current.filter((i) => i.status === 'due'),
    // An unrecorded item matters now only once its first interval has passed.
    unverified: current.filter(
      (i) => i.status === 'verify' && scheduledMiles(i.due.rule!, 0, from).length > 0,
    ),
  }
}

const jobAction = (action: Action): Rule['action'] =>
  action === 'Inspected' ? 'Inspect' : action === 'Rotated' ? 'Rotate' : 'Replace'
/** Use the chart's line when it describes the same work. Otherwise price the part alone. */
export function jobFor(id: PartId): Job {
  const action = jobAction(defaultAction(id))
  const line = lines.find((l) => l.parts.includes(id))
  if (line) return { id: line.id, name: line.name, parts: line.parts, action }
  if (id === 'wheels') return { id, name: 'Wheel alignment', parts: [id], action: 'Inspect' }
  return { id, name: partInfo(id).name, parts: [id], action }
}
/** Items worth pricing by default. An inspection stays opt-in and covered work stays off. */
export const suggestedJobs = (stop?: Stop): Job[] =>
  (stop?.items ?? []).filter((i) => i.status !== 'covered' && i.action !== 'Inspect')

export const jobTitle = (job: Job) =>
  job.id === 'wheels'
    ? job.name
    : job.action + ' ' + job.name.replace(/^[A-Z](?=[a-z])/, (c) => c.toLowerCase())
export const jobWork = (jobs: Job[]): Work[] => {
  const seen = new Set<PartId>()
  return jobs.flatMap((job) =>
    job.parts.flatMap((part): Work[] => {
      if (seen.has(part) || !partIds.includes(part)) return []
      seen.add(part)
      if (job.id === 'wheels') return [{ part, action: 'Aligned' }]
      return [
        {
          part,
          action: ({ Replace: 'Replaced', Inspect: 'Inspected', Rotate: 'Rotated' } as const)[
            job.action
          ],
        },
      ]
    }),
  )
}

export function planSummary(plan: Plan, miles?: number) {
  const stop = plan.stops.find((s) => s.miles === miles) ?? plan.stops[0]
  if (!stop) return 'Add an odometer reading to build a mileage schedule.'
  const list = (items: Item[]) =>
    items.map((i) => jobTitle(i).toLowerCase().replace('cvt', 'CVT')).join(', ')
  const pick = (status: Status) => stop.items.filter((i) => i.status === status)
  const gap =
    plan.pace.reading !== null
      ? ' is ' + mileage(stop.miles - plan.pace.reading) + ' from the last reading'
      : ' is next'
  return [
    plan.now.length ? 'Due now: ' + list(plan.now) + '.' : '',
    'The ' +
      number(stop.miles) +
      '-mile service' +
      gap +
      (stop.date
        ? ', around ' +
          shortDate(stop.date) +
          ' if you keep driving about ' +
          number(yearlyMiles(plan.pace)!) +
          ' mi a year'
        : '') +
      '.',
    pick('due').length ? 'Due by then: ' + list(pick('due')) + '.' : '',
    pick('verify').length
      ? 'Scheduled with no matching record: ' + list(pick('verify')) + '. Look for receipts first.'
      : '',
    pick('covered').length ? 'Not due yet by your records: ' + list(pick('covered')) + '.' : '',
  ]
    .filter(Boolean)
    .join(' ')
}

const fold = (line: string) => line.match(/.{1,60}/gu)!.join('\r\n ')
const escape = (text: string) => text.replace(/[\\;,]/g, '\\$&').replace(/\n/g, '\\n')
/** An all-day calendar event with a reminder a week earlier. */
export function calendarEvent(stop: Stop, now = new Date()) {
  const date = stop.by
  if (!date) return null
  const compact = (value: string) => value.replaceAll('-', '')
  const work = stop.items
    .filter((i) => i.status !== 'covered')
    .map((i) => jobTitle(i) + ': ' + i.detail)
  return [
    'BEGIN:VCALENDAR',
    'VERSION:2.0',
    'PRODID:-//Forester Roadbook//Maintenance//EN',
    'BEGIN:VEVENT',
    'UID:service-' + stop.miles + '@forester-roadbook',
    'DTSTAMP:' + now.toISOString().replace(/[-:]|\.\d+/g, ''),
    'DTSTART;VALUE=DATE:' + compact(date),
    'DTEND;VALUE=DATE:' + compact(addDays(date, 1)),
    'SUMMARY:' + escape('Forester ' + number(stop.miles) + '-mile service'),
    'DESCRIPTION:' + escape(['Date estimated from recorded mileage.', ...work].join('\n')),
    'BEGIN:VALARM',
    'ACTION:DISPLAY',
    'DESCRIPTION:Forester service',
    'TRIGGER:-P7D',
    'END:VALARM',
    'END:VEVENT',
    'END:VCALENDAR',
    '',
  ]
    .map((line) => (line ? fold(line) : line))
    .join('\r\n')
}
