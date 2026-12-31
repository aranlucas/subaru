import assert from 'node:assert/strict'
import { test } from 'node:test'
import { initialBook, emptyBook } from '../src/data/seed'
import { parts } from '../src/data/catalog'
import {
  calendarEvent,
  jobFor,
  jobWork,
  maintenancePlan,
  pace,
  scheduledMiles,
  suggestedJobs,
} from '../src/data/plan'
import { compareQuotes, quoteRequest, type Quote } from '../src/data/quotes'
import { searchHistory } from '../src/data/historySearch'
import type { Entry } from '../src/data/maintenance'

const now = '2026-12-30'
const names = (jobs: { id: string }[]) => jobs.map((j) => j.id)

test('mileage stops follow the printed Subaru chart', () => {
  assert.deepEqual(scheduledMiles(parts.cvt.rule, 0, 132000), [36000, 66000, 96000, 126000])
  assert.deepEqual(scheduledMiles(parts.plugs.rule, 0, 132000), [60000, 120000])
  assert.deepEqual(scheduledMiles(parts.fuelFilter.rule, 0, 200000), [72000, 192000])
  assert.deepEqual(scheduledMiles(parts.coolant.rule, 0, 220000), [137500, 212500])
  const plan = maintenancePlan(initialBook(), now)
  assert.deepEqual(
    plan.stops.map((s) => s.miles),
    [120000, 126000, 132000, 137500],
  )
})

test('recorded pace dates a stop without changing the odometer', () => {
  const book = initialBook()
  const drive = pace(book, now)
  assert.equal(drive.reading, 118308)
  assert.ok(Math.abs(drive.daily! - 12895 / 472) < 1e-9)
  assert.equal(drive.estimate, 118417)
  assert.equal(maintenancePlan(book, now).stops[0].date, '2027-02-26')
  assert.deepEqual(pace(emptyBook(), now), { reading: null, daily: null, estimate: null })
  assert.equal(maintenancePlan(emptyBook(), now).stops[0].by, undefined)
  // One reading cannot establish a rate.
  book.entries = book.entries.filter((e) => e.date === '2026-12-26')
  assert.equal(pace(book, now).daily, null)
})

test('the log decides what each stop needs', () => {
  const book = initialBook()
  const [first, second, third, coolant] = maintenancePlan(book, now).stops
  const status = (id: string) => first.items.find((i) => i.id === id)?.status
  assert.equal(status('plugs'), 'verify')
  for (const id of ['oil', 'airFilter', 'cabinFilter', 'tires', 'brakes'])
    assert.equal(status(id), 'covered')
  assert.deepEqual(names(suggestedJobs(first)), ['plugs', 'brakeFluid'])
  // Oil and rotation reach their time limit before 126,000 miles.
  assert.equal(second.by, '2027-06-21')
  assert.equal(third.by, '2027-12-26')
  assert.match(third.items.find((i) => i.id === 'oil')!.detail, /Repeats after the 126,000/)
  // This coolant has never been due, so a missing record is expected.
  assert.equal(coolant.items[0].status, 'due')
  const plugs: Entry = {
    id: crypto.randomUUID(),
    date: '2026-12-29',
    mileage: 118400,
    shop: '',
    cost: null,
    notes: '',
    work: [{ part: 'plugs', action: 'Replaced' }],
  }
  book.entries.push(plugs)
  assert.deepEqual(names(suggestedJobs(maintenancePlan(book, now).stops[0])), ['brakeFluid'])
  assert.deepEqual(names(maintenancePlan(book, '2027-07-01').now), ['oil', 'airFilter', 'tires'])
})

test('severe driving adds its shorter oil interval', () => {
  const book = initialBook()
  book.settings.use = ['short']
  assert.equal(maintenancePlan(book, now, 2).stops[1].miles, 123000)
})

test('quote requests stay within what Haggle Bells accepts', () => {
  const jobs = suggestedJobs(maintenancePlan(initialBook(), now).stops[0])
  assert.equal(
    quoteRequest(jobs, 'Tacoma, WA').text,
    'I need spark plugs and brake fluid replaced for a 2020 Subaru Forester in Tacoma, WA.',
  )
  assert.match(
    quoteRequest([jobFor('rearPads')], '98402').text!,
    /rear brake pads .* price rotors separately/,
  )
  assert.match(quoteRequest([jobFor('rearPads'), jobFor('rearRotors')], '').text!, /include rotors/)
  // Without this wording Haggle Bells prices pads instead.
  assert.doesNotMatch(quoteRequest([jobFor('rearRotors')], '').text!, /rear brake/)
  assert.ok(quoteRequest([jobFor('rearPads'), ...jobs], '').problem)
  assert.ok(quoteRequest(jobs, '12 Main Street').problem)
  assert.ok(quoteRequest([], '').problem)
  const everything = maintenancePlan(initialBook(), now).stops[0].items
  assert.ok(quoteRequest(everything, '').problem)
})

test('only recent, complete quotes for the same work are ranked', () => {
  const jobs = [jobFor('plugs')]
  const quote = (id: string, total: number, extra: Partial<Quote> = {}): Quote => ({
    id,
    shop: id,
    total,
    complete: true,
    date: now,
    jobs,
    ...extra,
  })
  const ranked = compareQuotes(
    [
      quote('partial', 90, { complete: false }),
      quote('high', 300),
      quote('old', 100, { date: '2026-12-01' }),
      quote('low', 250),
      quote('other', 50, { jobs: [jobFor('oil')] }),
    ],
    jobs,
    now,
  )
  assert.deepEqual(names(ranked.slice(0, 2)), ['low', 'high'])
  assert.deepEqual([ranked[0].extra, ranked[1].extra], [0, 50])
  assert.equal(ranked.filter((q) => q.issue).length, 3)
  assert.deepEqual(jobWork([jobFor('oil')]), [
    { part: 'oil', action: 'Replaced' },
    { part: 'oilFilter', action: 'Replaced' },
  ])
})

test('calendar events use the booking date and fold long lines', () => {
  const [stop] = maintenancePlan(initialBook(), now).stops
  const event = calendarEvent(stop, new Date('2026-12-30T10:00:00Z'))!
  assert.match(event, /DTSTART;VALUE=DATE:20270226\r\nDTEND;VALUE=DATE:20270227/)
  assert.ok(event.split('\r\n').every((line) => line.length <= 75))
  assert.equal(calendarEvent({ ...stop, by: undefined }), null)
})

test('Ask plans future mileage, drafts quotes and leaves past mileage to the log', () => {
  const book = initialBook()
  assert.match(searchHistory(book, 'What about 126k?').answer, /126,000-mile service/)
  assert.match(searchHistory(book, 'What about 121k?').answer, /no upcoming stop/)
  assert.doesNotMatch(
    searchHistory(book, 'What service was done at 90,000 miles?').answer,
    /stop|schedule/i,
  )
  const draft = searchHistory(book, 'Draft a quote request for rear brake pads')
  assert.match(draft.answer, /I need rear brake pads/)
  assert.ok(draft.exact && draft.plan)
})
