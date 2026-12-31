import type { Job } from './plan'
import { today, validDay } from './maintenance'

export const haggleBells = 'https://haggle-bells-dtpg.sprites.app/'
const vehicle = '2020 Subaru Forester'
/** Haggle Bells accepts this many characters for the work, excluding the town. */
const maxWork = 160

const join = (names: string[]) =>
  names.length < 2 ? (names[0] ?? '') : names.slice(0, -1).join(', ') + ' and ' + names.at(-1)
const lower = (name: string) => name.replace(/^[A-Z](?=[a-z])/, (c) => c.toLowerCase())
// "Rear brake" work reads as a pad replacement in Haggle Bells.
const shopName = (job: Job) =>
  job.id === 'rearRotors'
    ? 'both rear rotors'
    : job.id === 'frontRotors'
      ? 'both front rotors'
      : lower(job.name)
const isPads = (job: Job) => job.id === 'frontPads' || job.id === 'rearPads'

export type QuoteRequest = { text: string; problem?: undefined } | { text?: undefined; problem: string }
/** Plain wording for Haggle Bells. It contains the work, the model and a town,
 * never the car's history, mileage, a budget or a competing price. */
export function quoteRequest(jobs: Job[], town: string): QuoteRequest {
  if (!jobs.length) return { problem: 'Choose at least one service.' }
  const place = town.trim()
  if (place && !/^(?:\d{5}|[\p{L}][\p{L} .,'’-]{1,58})$/u.test(place))
    return { problem: 'Use a town or a five-digit ZIP code.' }
  const where = place ? ' in ' + place : ''
  const pads = jobs.filter(isPads)
  if (pads.length) {
    // Haggle Bells has a separate brake-pad workflow and would drop other work.
    const rotors = jobs.filter((j) => j.id === 'frontRotors' || j.id === 'rearRotors')
    const paired =
      rotors.length === pads.length &&
      pads.every((p) => rotors.some((r) => r.id === p.id.replace('Pads', 'Rotors')))
    if (jobs.length > pads.length && !(paired && jobs.length === pads.length * 2))
      return { problem: 'Request brake pads separately from other work.' }
    const axle = pads.length === 2 ? 'front and rear' : pads[0].id === 'rearPads' ? 'rear' : 'front'
    return {
      text: `I need ${axle} brake pads for a ${vehicle}${where}, installed, ${paired ? 'include' : 'price'} rotors${paired ? '' : ' separately'}.`,
    }
  }
  const phrases = (['Replace', 'Rotate', 'Inspect'] as const).flatMap((action) => {
    const names = jobs
      .filter((j) => j.action === action && j.id !== 'oil' && j.id !== 'wheels')
      .map(shopName)
    const verb = { Replace: 'replaced', Rotate: 'rotated', Inspect: 'inspected' }[action]
    return names.length ? [join(names) + ' ' + verb] : []
  })
  if (jobs.some((j) => j.id === 'oil')) phrases.unshift('full synthetic oil change with a new filter')
  if (jobs.some((j) => j.id === 'wheels')) phrases.push('wheel alignment')
  const work = phrases.join(', ') + ' for a ' + vehicle
  if (work.length > maxWork)
    return { problem: 'This is too long for one request. Remove a service or two.' }
  return { text: 'I need ' + work + where + '.' }
}

export type Quote = {
  id: string
  shop: string
  total: number
  /** The owner confirmed the price covers all the work, fees and tax. */
  complete: boolean
  date: string
  jobs: Job[]
}
const freshDays = 14
const signature = (jobs: Job[]) =>
  jobs
    .map((j) => j.id + ':' + j.action)
    .sort()
    .join('|')
export type RankedQuote = Quote & { issue?: string; extra?: number }
/** Rank only like-for-like totals. Everything else stays visible with the reason. */
export function compareQuotes(quotes: Quote[], jobs: Job[], now = today()): RankedQuote[] {
  const ranked = quotes.map((quote): RankedQuote => {
    const age = (Date.parse(now) - Date.parse(quote.date)) / 86400000
    const issue =
      signature(quote.jobs) !== signature(jobs)
        ? 'Different work'
        : !quote.complete
          ? 'Total not confirmed'
          : age > freshDays
            ? 'Over 14 days old'
            : undefined
    return { ...quote, issue }
  })
  ranked.sort((a, b) => Number(!!a.issue) - Number(!!b.issue) || a.total - b.total)
  const best = ranked.find((q) => !q.issue)
  return ranked.map((q) => (q.issue || !best ? q : { ...q, extra: q.total - best.total }))
}

// Quotes stay in this browser. The hosted log is readable by anyone with its link.
const key = 'roadbook-quotes'
function isQuote(q: Quote) {
  return (
    !!q &&
    typeof q.id === 'string' &&
    typeof q.shop === 'string' &&
    Number.isFinite(q.total) &&
    q.total > 0 &&
    typeof q.complete === 'boolean' &&
    typeof q.date === 'string' &&
    validDay(q.date) &&
    Array.isArray(q.jobs) &&
    q.jobs.every(
      (j) => j && typeof j.id === 'string' && typeof j.name === 'string' && Array.isArray(j.parts),
    )
  )
}
export function readQuotes(): Quote[] {
  try {
    const saved = JSON.parse(localStorage.getItem(key) ?? '[]')
    return Array.isArray(saved) ? saved.filter(isQuote) : []
  } catch {
    return []
  }
}
export function saveQuotes(quotes: Quote[]) {
  try {
    localStorage.setItem(key, JSON.stringify(quotes))
    return true
  } catch {
    return false
  }
}
