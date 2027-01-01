import { parts, partInfo, partIds, type PartId } from './catalog'
import {
  forecast,
  currentMileage,
  recordTitle,
  timeline,
  shortDate,
  sortedEntries,
  workFor,
  mileage,
  dollars,
  ruleText,
  type Book,
  type Entry,
} from './maintenance'

export type Hit = {
  id: string
  date: string
  mileage: number | null
  title: string
  shop: string
  page?: number
  part?: PartId
  cost: number | null
}
export type Findings = {
  answer: string
  records: Hit[]
  matches: number
  parts: PartId[]
  source: 'SQLite' | 'Browser'
  mode: 'lookup' | 'ai'
}
export const questions = [
  'When did I last change the rear brake pads?',
  'Were my oil changes on time?',
  'What should I check at 120,000 miles?',
  'When is my next tire rotation?',
]
const synonyms: [PartId, RegExp][] = [
  ['rearBumper', /(rear|back).{0,9}(bumper|fascia)|reflectors?/],
  ['frontBumper', /front.{0,9}(bumper|fascia)|grille?/],
  ['brakeFluid', /brake fluid/],
  ['lines', /brake (line|hose)/],
  ['tailLights', /(tail|rear|brake) ?(light|lamp)/],
  ['rearPads', /(rear|back).{0,17}(brake|pad)|pads?.{0,12}(rear|back)/],
  ['frontPads', /front.{0,12}(pad|brake)|pads?.{0,9}front/],
  ['rearRotors', /(rear|back).{0,13}(disc|rotor)/],
  ['frontRotors', /front.{0,13}(disc|rotor)/],
  ['parkingBrake', /parking brake|handbrake/],
  ['calipers', /caliper/],
  ['brakeCheck', /brak|pads?\b|rotors?/],
  ['bearing', /hub|bearings?/],
  ['wheels', /align|\brims?\b|alloy/],
  ['tires', /michelin|crossclimate|\bt[yıi]re|rotation|rotat(ed|e|ing)|tread/],
  ['cabinFilter', /cabin|pollen|hvac/],
  ['airFilter', /air (cleaner|filter)|intake filter/],
  ['oilFilter', /oil filter/],
  ['rearDiff', /rear (diff|gear)/],
  ['frontDiff', /front (diff|gear)/],
  ['oil', /\boil\b|lube/],
  ['plugs', /spark|plugs?/],
  ['belt', /belt/],
  ['battery', /battery|12[- ]?v/],
  ['alternator', /alternator/],
  ['driveshaft', /drive ?shaft|propeller/],
  ['cvt', /\bcvt|transmission|gearbox/],
  ['hoses', /(coolant|radiator) hose/],
  ['coolant', /antifreeze|coolant/],
  ['radiator', /radiator/],
  ['struts', /strut|suspension|shock/],
  ['rearWiper', /(rear|back).{0,9}wiper/],
  ['wipers', /wiper/],
  ['fuelFilter', /fuel filter/],
  ['headlights', /headlight|headlamp/],
]
export function understoodPart(text: string): PartId | undefined {
  const q = text.toLowerCase()
  if (q.includes('rotor') || q.includes('disc')) {
    if (/rear|back/.test(q)) return 'rearRotors'
    if (q.includes('front')) return 'frontRotors'
  }
  return (
    synonyms.find(([, pattern]) => pattern.test(q))?.[0] ??
    partIds.find((id) => q.includes(parts[id].name.toLowerCase()))
  )
}
function record(e: Entry): Hit {
  return {
    id: e.id,
    date: e.date,
    mileage: e.mileage,
    title: recordTitle(e),
    shop: e.shop,
    part: e.work[0]?.part,
    page: e.page,
    cost: e.cost,
  }
}
const describe = (e: Entry) =>
  shortDate(e.date) +
  (e.mileage != null ? ' at ' + mileage(e.mileage) : ' (mileage unrecorded)') +
  (e.shop ? ' · ' + e.shop : '')
export function searchHistory(
  book: Book,
  question: string,
  source: Findings['source'] = 'Browser',
  hint?: PartId,
): Findings {
  const q = question.trim().toLowerCase()
  const year = q.match(/\b20\d\d\b/)?.[0]
  const all = sortedEntries(book.entries)
  const visits = all.filter((e) => e.kind !== 'registration')
  const id = understoodPart(q) ?? hint
  const odometer = currentMileage(book)
  const result = (answer: string, rows: Entry[], parts: PartId[] = []): Findings => ({
    answer,
    records: rows.slice(0, 8).map(record),
    matches: rows.length,
    parts,
    source,
    mode: 'lookup',
  })
  if (
    /120[ ,]?000|120k|major service|due soon|what( is|’s|'s)? (next|due)|what (should|do) i (need|check)|coming up/.test(
      q,
    ) &&
    !id
  ) {
    const check: PartId[] = [
      'plugs',
      'brakeFluid',
      'airFilter',
      'belt',
      'bearing',
      'brakeCheck',
      'frontDiff',
      'rearDiff',
    ]
    const missing = check.filter((p) => !forecast(p, book).last)
    const gap = odometer != null ? 120000 - odometer : null
    const miles =
      gap !== null && gap >= 0
        ? 'The 120,000-mile service is ' + mileage(gap) + ' from the last reading. '
        : ''
    const tasks = missing.length
      ? 'Confirm prior work on ' + missing.map((p) => parts[p].name.toLowerCase()).join(', ') + '. '
      : ''
    return result(
      miles +
        tasks +
        'Review the Subaru schedule and any receipts before approving replacements. Missing entries can mean missing records.',
      visits.filter((e) => check.some((p) => workFor(e, p))),
      check,
    )
  }
  const base = /registr|title|tabs/.test(q) ? all.filter((e) => e.kind === 'registration') : visits
  const shops = [...new Set(base.map((e) => e.shop).filter((s) => s.length > 3))].filter((s) =>
    q.includes(s.toLowerCase()),
  )
  let rows = base.filter(
    (e) =>
      (!year || e.date.startsWith(year)) &&
      (!id || workFor(e, id)) &&
      (!shops.length || shops.includes(e.shop)),
  )
  const carfax = /carfax (only|history|records)|only carfax/.test(q)
  if (carfax) rows = rows.filter((e) => e.reportId === 'car-care')
  const onTime = /on time|\blate\b|\bgaps?\b|\boverdue\b|longest|regular|intervals|often/.test(q)
  if (onTime && (!id || partInfo(id).rule)) {
    const item = id ?? 'oil'
    const spans = timeline(item, book).filter((t) => !year || t.entry.date.startsWith(year))
    const timely = spans.filter((s) => s.status === 'On time').length
    const long = spans.filter((s) => s.status === 'Long gap').length
    const uncertain = spans.length - long - timely
    const answer = spans.length
      ? parts[item].name +
        ' met the interval ' +
        timely +
        ' of ' +
        spans.length +
        ' times. ' +
        long +
        ' gaps exceeded the time or mileage limit and ' +
        uncertain +
        ' could not be verified. A missing receipt can explain a gap.'
      : 'There are too few comparable ' + parts[item].name.toLowerCase() + ' visits to judge timing.'
    return result(
      answer,
      spans.map((t) => t.entry),
      [item],
    )
  }
  if (/cost|\bpay\b|paid|spen[dt]|charge|expensive|price/.test(q)) {
    const known = rows.filter((e) => e.cost !== null)
    const total = known.reduce((s, e) => s + (e.cost ?? 0), 0)
    return result(
      known.length
        ? dollars(total) +
            ' in recorded costs for ' +
            known.length +
            ' of ' +
            rows.length +
            ' visits. Each cost covers the whole visit.'
        : 'There are no recorded charges for these visits. Blank costs are unknown.',
      rows,
      id ? [id] : [],
    )
  }
  if (id) {
    const spec = partInfo(id)
    const due = forecast(id, book)
    if (
      /when.*(due|next)|how (soon|long until)|time left|should i|schedule|how many miles (left|until)/.test(
        q,
      )
    ) {
      const text = due.rule
        ? ruleText(due.rule, due.first) + '. ' + due.summary + '.'
        : 'This is a condition-based item. ' + spec.shop
      return result(
        spec.name + ' — ' + text + (due.rule?.months ? ' Use the earlier limit.' : ''),
        rows,
        [id],
      )
    }
    const rotation = id === 'tires' && /rotat/.test(q)
    if (rotation) rows = rows.filter((e) => workFor(e, id)?.action === 'Rotated')
    else if (/replac|chang|install|new tires|mounted/.test(q) && id !== 'brakeCheck') {
      rows = rows.filter((e) => ['Replaced', 'Installed'].includes(workFor(e, id)!.action))
    }
    if (!rows.length)
      return result(
        'I found no matching ' +
          spec.name.toLowerCase() +
          ' record' +
          (year ? ' in ' + year : '') +
          '. Check the original invoices before assuming the work was missed.',
        [],
        [id],
      )
    const latest = rows[0],
      work = workFor(latest, id)!
    const tire =
      id === 'tires' && book.settings.dashboard?.tireName
        ? ' The current set is listed as ' + book.settings.dashboard.tireName + '.'
        : ''
    return result(
      parts[work.part].name +
        ' · ' +
        work.action.toLowerCase() +
        ' on ' +
        describe(latest) +
        '. ' +
        rows.length +
        ' matching ' +
        (rows.length === 1 ? 'visit.' : 'visits.') +
        tire,
      rows,
      [id],
    )
  }
  if (/odometer|mile(age|s)|reading/.test(q) && !year) {
    const e = visits.find((r) => r.mileage === odometer)
    return result(
      odometer !== null
        ? 'The latest recorded reading is ' +
            mileage(odometer) +
            (e ? ' on ' + shortDate(e.date) : '') +
            '.'
        : 'There is no mileage reading.',
      e ? [e] : [],
    )
  }
  if (
    !year &&
    !shops.length &&
    !/recent|service|record|history|done|today|work|last|visit|summari|registration|title|tabs/.test(q)
  ) {
    return result(
      'Ask about a part, shop, year, service interval, mileage or recorded cost. I can look up the Forester’s service history.',
      [],
    )
  }
  const e = rows[0]
  return result(
    e
      ? rows.length +
          ' matching ' +
          (rows.length === 1 ? 'record' : 'records') +
          '. Most recent was ' +
          recordTitle(e) +
          ' on ' +
          describe(e) +
          '.'
      : 'No matching records found.',
    rows,
  )
}
