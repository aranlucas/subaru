import type { Book, Entry, Settings } from './maintenance'

export type PublicBook = { settings: Settings; entries: Entry[] }
export type RemoteState = PublicBook & { version: number; owner: boolean }

// Values in every outgoing mutation are enumerated explicitly. A document's
// bytes, file name, local attachment id and source URL never enter the API.
export function publicBook(book: Book): PublicBook {
  const { mileage, startDate, use, paint, rails, wheelDesign, lamps, tint, wheels, dashboard } = book.settings
  const settings: Settings = { mileage, startDate, use, paint, rails, wheelDesign, lamps, tint, wheels }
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
  // "Jan 2024", "for 2024" and "for 5000 miles" share a plate's shape.
  // "MI" is also Michigan, so it only excuses a number after a listed word.
  const plate =
    /\b(?!(?:JAN|FEB|MAR|APR|MAY|JUN|JUL|AUG|SEP|OCT|NOV|DEC|THE|FOR|AND|ALL|WAS|DID|MID|END|DUE)\s(?:20\d\d|\d{4}\sMI)\b)(?![A-Z]{3}\s\d{4}\s(?:MILES|KM)\b)[A-Z]{3}[\s-]?\d{4}\b/
  // A shop called Vincent's or a license plate light is not an identifier.
  const labeled =
    /\b(?:V\.?I\.?N\.?(?![A-Z]+\b)|LICENSE\s*NO\.?|LICEN[SC]E\s*PLATE(?!\s(?:LIGHT|LAMP|BULB|BRACKET|FRAME|HOLDER|COVER|SCREW)S?\b)|PLATE\s*(?:NO\.?|NUMBER|#)|REGISTRATION\s*(?:NO\.?|NUMBER))\s*[:#=-]?\s*[A-Z0-9-]{3,}/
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
