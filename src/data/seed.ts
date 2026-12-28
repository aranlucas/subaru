import history from './history.json'
import type { Book, Entry } from './maintenance'
import { factoryFinish } from './finish'

const rearPadService: Entry = {
  id: 'owner-2026-12-28-rear-pads',
  date: '2026-12-28',
  mileage: null,
  shop: '',
  cost: null,
  kind: 'service',
  notes: 'Rear brake pads replaced. Confirmed by owner.',
  work: [{ part: 'rearPads', action: 'Replaced' }],
}
// Only apply owner updates to a log still using this car's original history.
// A later edit or deletion must survive reloads and backup restores.
export function includeOwnerUpdates(book: Book): Book {
  if ((book.settings.seedRevision ?? 0) >= 1) return book
  const match = book.entries.some(
    (e) =>
      e.id === rearPadService.id ||
      (e.date === rearPadService.date &&
        e.work.some((w) => w.part === 'rearPads' && ['Replaced', 'Installed'].includes(w.action))),
  )
  if (!match && book.entries.some((e) => e.reportId === 'car-care' && e.id === 'care-2026-12-26')) {
    book.entries.unshift(structuredClone(rearPadService))
  }
  book.settings.seedRevision = 1
  return book
}
export const emptyBook = (): Book => ({
  settings: { ...factoryFinish, mileage: null, startDate: '', use: [] },
  entries: [],
  reports: [],
})
export function initialBook(): Book {
  const book = emptyBook()
  const asOf = '2026-12-28'
  book.settings.dashboard = {
    asOf,
    tireName: 'Michelin CrossClimate2',
    tireSize: '17-inch',
    tradeIn: 7510,
    recalls: 0,
    brakeMonths: 12,
    treadYears: 4,
  }
  book.entries = structuredClone(history) as Entry[]
  const copy = book.entries
    .map((e) =>
      [
        e.date,
        e.mileage != null ? e.mileage + ' mi' : 'Mileage unavailable',
        e.shop,
        'Page ' + e.page,
        e.notes,
      ].join('\n'),
    )
    .join('\n\n')
  book.reports = [
    {
      id: 'car-care',
      name: 'CARFAX Car Care · Service history.txt',
      imported: asOf,
      file: new Blob(['Service history · ' + asOf + '\n\n' + copy], { type: 'text/plain' }),
    },
  ]
  return includeOwnerUpdates(book)
}
