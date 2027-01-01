import { dollars, shortDate } from '../src/data/maintenance'

type Facts = { visits: { date: string; cost: number | null }[] }
const numbers = (text: string) => text.replaceAll(',', '').match(/\d+/g) ?? []

/** Accept only numbers from the lookup, either as stored or as a person would
 * write them: 2026-02-03 is also Feb 3, 2026 and 89.5 is also $89.50. */
export function evidenceCheck(facts: Facts) {
  const written = facts.visits.map((v) => shortDate(v.date) + ' ' + (v.cost === null ? '' : dollars(v.cost)))
  const known = new Set([JSON.stringify(facts), ...written].flatMap(numbers))
  return (text: string) => numbers(text).every((n) => known.has(n))
}
