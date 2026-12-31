import type { Book, Entry, Settings } from './maintenance'

export type PublicBook = { settings: Settings; entries: Entry[] }
export type RemoteState = PublicBook & { version: number; owner: boolean }

// Values in every outgoing mutation are enumerated explicitly. A document's
// bytes, file name, local attachment id and source URL never enter the API.
export function publicBook(book: Book): PublicBook {
  const { mileage, mileageDate, startDate, use, paint, rails, wheelDesign, lamps, tint, wheels, dashboard } = book.settings
  const settings: Settings = { mileage, mileageDate, startDate, use, paint, rails, wheelDesign, lamps, tint, wheels }
  if (dashboard) {
    const {
      asOf,
      valueDate,
      recallDate,
      tradeIn,
      recalls,
      registration,
      tireName,
      tireSize,
      tread,
      treadYears,
      brakeMonths,
    } = dashboard
    settings.dashboard = {
      asOf,
      valueDate,
      recallDate,
      tradeIn,
      recalls,
      registration,
      tireName,
      tireSize,
      tread,
      treadYears,
      brakeMonths,
    }
  }
  const entries = book.entries.map(
    ({ id, date, mileage, cost, shop, notes, kind, work, reportId, page }) => ({
      id,
      date,
      mileage,
      cost,
      shop,
      notes,
      kind,
      work: work.map(({ part, action }) => ({ part, action })),
      ...(reportId === 'car-care' ? { reportId, page } : {}),
    }),
  )
  return { settings, entries }
}

// Refuse the entire write instead of silently stripping ambiguous receipt
// text. Also used before submitting a chat question or a local import.
export function containsIdentifier(value: string) {
  const s = value.normalize('NFKC').toUpperCase()
  const vin =
    /\b(?=[A-HJ-NPR-Z0-9-]{17,22}\b)(?=[A-HJ-NPR-Z0-9-]*\d)(?:[A-HJ-NPR-Z0-9]-?){16}[A-HJ-NPR-Z0-9]\b/
  const plate = /\b[A-Z]{3}[\s-]?\d{4}\b/
  const labeled =
    /\b(?:V\.?I\.?N\.?|LICENSE\s*(?:PLATE|NO\.?)|LICENCE\s*PLATE|PLATE\s*(?:NO\.?|NUMBER|#)|REGISTRATION\s*(?:NO\.?|NUMBER))\s*[:#=-]?\s*[A-Z0-9-]{3,}/
  return (
    vin.test(s) ||
    plate.test(s) ||
    labeled.test(s) ||
    /CARFAX\.COM\/[^\s]*GARAGE\/|[\w.+-]+@[\w.-]+\.\w{2,}/.test(s)
  )
}
export function checkPublicBook(book: PublicBook) {
  const d = book.settings.dashboard
  if (
    [d?.tireName, d?.tireSize, ...book.entries.flatMap((e) => [e.shop, e.notes])].some(
      (v) => v && containsIdentifier(v),
    )
  )
    throw new Error(
      'Remove vehicle identifiers, private links and email addresses before sharing these records.',
    )
}
