import { jobTitle, maintenancePlan, suggestedJobs, type Item } from './plan'
import { addMonths, mileage, number, shortDate, today, type Book } from './maintenance'

export type Reminder = {
  /** What this message covers. A key already sent stays quiet until it repeats. */
  keys: string[]
  kind: 'due' | 'service' | 'mileage'
  title: string
  body: string
  path: string
}
/** The date each key was last sent. */
export type Sent = Record<string, string>
export type Upcoming = { date: string; title: string }

const addDays = (date: string, days: number) =>
  new Date(Date.parse(date) + days * 86400000).toISOString().slice(0, 10)
const sentence = (names: string[]) => {
  const text =
    names.length < 2 ? (names[0] ?? '') : names.slice(0, -1).join(', ') + ' and ' + names.at(-1)
  return text.charAt(0).toUpperCase() + text.slice(1).toLowerCase().replace('cvt', 'CVT')
}
const others = (count: number) => (count ? ` ${count} more to check.` : '')

/** Find the one message worth sending on a day, most urgent first. */
export function chooseReminder(book: Book, sent: Sent, now = today()): Reminder | null {
  const plan = maintenancePlan(book, now)
  // Overdue work repeats monthly until the log shows it was done.
  const month = addDays(now, -30)
  const keyOf = (item: Item) => ['due', item.id, item.due.miles ?? '', item.due.date ?? ''].join(':')
  const keys = plan.now.map(keyOf)
  if (keys.some((key) => !sent[key] || sent[key] <= month))
    return {
      keys,
      kind: 'due',
      title:
        plan.now.length === 1 ? 'Forester service due' : `${plan.now.length} Forester services due`,
      body: sentence(plan.now.map(jobTitle)) + '. Already done? Add it to your log.',
      path: '/#plan',
    }

  // Estimated mileage carries the search past a stop whose notices have gone
  // out, so the next one is still found when nobody updates the odometer.
  for (const stop of plan.stops) {
    const open = stop.items.filter((i) => i.status !== 'covered')
    if (!stop.by || !open.length) continue
    // Each notice is sent once. A late start skips the month-ahead notice.
    const stage = stop.by <= addDays(now, 7) ? 7 : stop.by <= addDays(now, 30) ? 30 : 0
    const key = `service:${stop.miles}:${stage}`
    if (!stage || sent[key]) continue
    const priced = suggestedJobs(stop)
    const list = priced.length ? sentence(priced.map(jobTitle)) + '.' : ''
    return {
      keys: [key],
      kind: 'service',
      title: `${number(stop.miles)}-mile service by ${shortDate(stop.by)}`,
      body:
        (list + others(open.length - priced.length)).trim() +
        (stage === 30 ? ' Good time to get quotes.' : ''),
      path: '/#plan',
    }
  }

  // Dates drift without a recent reading.
  const { readDate, reading } = plan.pace
  if (readDate && reading !== null && readDate <= addMonths(now, -3)) {
    const key = 'mileage:' + readDate
    if (!sent[key] || sent[key] <= addDays(now, -90))
      return {
        keys: [key],
        kind: 'mileage',
        title: 'What’s the Forester’s mileage?',
        body: `The last dated reading was ${mileage(reading)} on ${shortDate(readDate)}. Update it to keep service dates accurate.`,
        path: '/#plan',
      }
  }
  return null
}

/** Look ahead day by day, so the preview always agrees with what will be sent. */
export function nextReminder(book: Book, sent: Sent, from = today()): Upcoming | null {
  for (let day = 0; day < 400; day++) {
    const date = addDays(from, day)
    const found = chooseReminder(book, sent, date)
    if (found) return { date, title: found.title }
  }
  return null
}

const pushHosts = [
  'fcm.googleapis.com',
  'web.push.apple.com',
  '.push.apple.com',
  '.push.services.mozilla.com',
  '.notify.windows.com',
]
/** Only contact a browser vendor's push service, never an arbitrary address. */
export function isPushEndpoint(value: string) {
  try {
    const { protocol, hostname, port, username } = new URL(value)
    return (
      protocol === 'https:' &&
      !port &&
      !username &&
      pushHosts.some((host) => (host.startsWith('.') ? hostname.endsWith(host) : hostname === host))
    )
  } catch {
    return false
  }
}

export type ReminderStatus = {
  publicKey: string
  devices: number
  /** Miles a year behind the estimated dates. */
  yearly: number | null
  /** Whether the requesting browser is one of them. */
  enabled: boolean
  next: Upcoming | null
  last: { date: string; title: string } | null
}
