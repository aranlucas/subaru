import assert from 'node:assert/strict'
import { test } from 'node:test'
import { initialBook, includeOwnerUpdates } from '../src/data/seed'
import {
  addMonths,
  currentMileage,
  forecast,
  timeline,
  workFor,
  type Entry,
} from '../src/data/maintenance'
import { searchHistory } from '../src/data/historySearch'
import { parseCarfax } from '../src/data/carfax'
import { makeBackup, restoreBackup } from '../src/data/store'
import { checkPublicBook, containsIdentifier, publicBook } from '../src/data/publicBook'
import { mutation } from '../worker/schema'
import { evidenceCheck } from '../worker/evidence'
import { createElement } from 'react'
import { renderToStaticMarkup } from 'react-dom/server'
import Dashboard from '../src/components/Dashboard'
import type { Actions } from '../src/components/common'

test('included history has service and registration visits without mileage guesses', () => {
  const book = initialBook()
  assert.equal(book.entries.length, 29)
  assert.equal(book.entries.filter((e) => e.kind === 'service').length, 26)
  assert.equal(book.entries[0].mileage, null)
  assert.equal(currentMileage(book), 118308)
  const brake = forecast('brakeCheck', book, '2026-12-28')
  assert.equal(brake.last?.date, '2026-12-28')
  assert.equal(brake.lastCheck?.date, '2024-10-24')
  assert.equal(brake.date, '2027-12-28')
  assert.equal(brake.miles, undefined)
  assert.equal(brake.label, 'Tracked')
  for (const id of ['frontPads', 'brakeFluid', 'rearRotors'] as const)
    assert.equal(workFor(book.entries[0], id), undefined)
  assert.equal(workFor(book.entries[0], 'brakeCheck')?.part, 'rearPads')
  const rotor: Entry = { ...book.entries[0], work: [{ part: 'frontRotors', action: 'Installed' }] }
  assert.equal(workFor(rotor, 'brakeCheck')?.part, 'frontRotors')
  assert.equal(
    workFor({ ...rotor, work: [{ part: 'rearPads', action: 'Inspected' }] }, 'brakeCheck'),
    undefined,
  )
})

test('owner updates are applied once on old devices and respect later deletions', () => {
  const book = initialBook()
  book.entries.shift()
  delete book.settings.seedRevision
  assert.equal(includeOwnerUpdates(book).entries.length, 29)
  assert.equal(includeOwnerUpdates(book).entries.length, 29)
  book.entries.shift()
  assert.equal(includeOwnerUpdates(book).entries.length, 28)
})

test('calendar and mileage both drive the reminder', () => {
  assert.equal(addMonths('2024-01-31', 1), '2024-02-29')
  const book = initialBook()
  const oil = forecast('oil', book, '2026-12-28')
  assert.equal(oil.date, '2027-06-26')
  assert.equal(oil.miles, 124308)
  assert.equal(forecast('oil', book, '2027-06-26').label, 'Due')
  book.settings.mileage = 124308
  assert.equal(forecast('oil', book, '2026-12-28').label, 'Due')
  const gaps = timeline('oil', book)
  assert.deepEqual(
    ['On time', 'Long gap', 'Unknown'].map((s) => gaps.filter((x) => x.status === s).length),
    [4, 10, 1],
  )
  assert.deepEqual([gaps[0].distance, gaps[0].late], [4528, 36])
  const tires = forecast('tires', book, '2026-12-28')
  assert.equal(tires.date, '2027-06-21')
  assert.equal(tires.miles, 124092)
  assert.equal(tires.last?.work.find((w) => w.part === 'tires')?.action, 'Replaced')
})

test('chat tool cites actual visits, distinguishes missing costs, and does not invent dates', () => {
  const book = initialBook()
  const brakes = searchHistory(book, 'When were the rear pads changed?')
  assert.equal(brakes.matches, 2)
  assert.deepEqual(
    brakes.records.map((r) => r.date),
    ['2026-12-28', '2023-01-31'],
  )
  assert.equal(brakes.records[0].mileage, null)
  assert.match(searchHistory(book, 'What did my last oil change cost?').answer, /unknown/i)
  assert.match(searchHistory(book, 'When is the next oil change?').answer, /124,308/)
  assert.match(searchHistory(book, 'Were my oil changes on time?').answer, /4 of 15/)
  assert.match(searchHistory(book, 'What about 120k?').answer, /1,692/)
  assert.equal(searchHistory(book, 'When did I last replace my spark plugs?').matches, 0)
})

test('public snapshot excludes attachments and rejects extra fields and identifiers', () => {
  const book = initialBook()
  book.reports.push({
    id: 'local-attachment',
    name: 'never-public.pdf',
    file: new Blob(['original bytes']),
    imported: '2026-01-01',
  })
  book.entries[0].reportId = 'local-attachment'
  book.entries[0].page = 13
  const snapshot = publicBook(book)
  const payload = { ...snapshot, version: 1 }
  assert.equal(mutation.safeParse(payload).success, true)
  assert.equal(mutation.safeParse({ ...payload, reports: book.reports }).success, false)
  assert.doesNotMatch(JSON.stringify(snapshot), /local-attachment|never-public|original bytes/)
  assert.doesNotThrow(() => checkPublicBook(snapshot))
  for (const sample of [
    'ABC 1234',
    'ABC-1234',
    'abc1234',
    '1M8GDM9AXKP042788',
    'VIN: testidentifier',
    'test@example.org',
    'https://www.carfax.com/Service/garage/12345/',
  ]) {
    assert.ok(containsIdentifier(sample), sample)
    snapshot.entries[0].shop = sample
    assert.throws(() => checkPublicBook(snapshot))
  }
})

test('CARFAX text distinguishes replacement wording from inspections', () => {
  const rows = parseCarfax(
    '10/14/2025  90,300 mi\nVehicle serviced\nCabin air filter replaced/cleaned\nBrakes checked',
  )
  assert.equal(rows.length, 1)
  assert.equal(rows[0].mileage, 90300)
  assert.ok(rows[0].work.some((w) => w.part === 'cabinFilter' && w.action === 'Replaced'))
  assert.ok(rows[0].work.some((w) => w.part === 'brakeCheck' && w.action === 'Inspected'))
})

test('backup round trip includes local originals and rejects corrupt archives', async () => {
  const book = initialBook()
  const copy = await restoreBackup(await makeBackup(book))
  assert.deepEqual(copy.entries, book.entries)
  assert.deepEqual(copy.settings, book.settings)
  assert.equal(await copy.reports[0].file.text(), await book.reports[0].file.text())
  await assert.rejects(restoreBackup(new Blob(['error'])))
})

test('questions reach the named part instead of a similar one', () => {
  const book = initialBook()
  const visit = { ...book.entries[1], reportId: undefined, page: undefined }
  const named = {
    rearWiper: 'When did I last replace the rear wiper?',
    lines: 'When were the rear brake lines replaced?',
    tailLights: 'When was the brake light replaced?',
    rearDiff: 'When was the rear differential oil changed?',
    hoses: 'When were the coolant hoses replaced?',
  } as const
  for (const [part, question] of Object.entries(named)) {
    const entry: Entry = {
      ...visit,
      id: part,
      date: '2026-12-27',
      work: [{ part: part as keyof typeof named, action: 'Replaced' }],
    }
    const found = searchHistory({ ...book, entries: [...book.entries, entry] }, question)
    assert.deepEqual(
      found.records.map((r) => r.id),
      [part],
      question,
    )
  }
  assert.equal(searchHistory(book, 'Show the entire service history').matches, 26)
  assert.match(searchHistory(book, 'What did I pay in 2024?').answer, /no recorded charges/)
})

test('an inspection moves the CVT to its repeat interval but keeps the first coolant change', () => {
  const book = initialBook()
  book.entries[1].work = [{ part: 'cvt', action: 'Inspected' }]
  assert.match(searchHistory(book, 'When is the CVT fluid due?').answer, /every 30,000 mi/)
  assert.equal(forecast('coolant', book).last?.work[0].action, 'Inspected')
  assert.match(searchHistory(book, 'When is the coolant due?').answer, /first at 137,500 mi/)
  assert.equal(forecast('coolant', book).first, true)
})

test('CARFAX interval names are not read as the odometer', () => {
  const report = (reading: string) =>
    parseCarfax(
      '09/10/2025\t' + reading + '\tExample Garage\n6,000 mile service performed\nOil and filter changed',
    )[0].mileage
  assert.equal(report('105,413'), 105413)
  assert.equal(report('105,413 miles'), 105413)
  assert.equal(report(''), null)
})

test('answers may restate recorded dates and costs but not introduce numbers', () => {
  const supported = evidenceCheck({ visits: [{ date: '2026-02-03', cost: 1089.5 }] })
  assert.ok(supported('Done on February 3, 2026 for $1,089.50.'))
  assert.ok(!supported('Done on February 4, 2026.'))
  assert.ok(!supported('It cost $1,090.'))
})

test('a renewal logged in the owner’s own words appears on the dashboard', () => {
  const book = initialBook()
  book.entries.unshift({
    ...book.entries[0],
    id: 'renewal',
    date: '2026-12-29',
    kind: 'registration',
    notes: 'Renewed tabs online',
    work: [],
  })
  const page = renderToStaticMarkup(createElement(Dashboard, { book, actions: {} as Actions }))
  assert.match(page, /Last recorded renewal · Dec 29, 2026/)
  // A title transfer alone is not a renewal, but one visit can record both.
  const latest = (notes: string) => {
    book.entries[0].notes = notes
    return renderToStaticMarkup(createElement(Dashboard, { book, actions: {} as Actions }))
  }
  assert.doesNotMatch(latest('Title issued or updated'), /renewal · Dec 29, 2026/)
  assert.match(latest('Title issued or updated\nRegistration issued or renewed'), /renewal · Dec 29, 2026/)
})
