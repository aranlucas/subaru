import assert from 'node:assert/strict'
import { createECDH, createHmac, createDecipheriv, randomBytes } from 'node:crypto'
import { test } from 'node:test'
import { generateRequestDetails, generateVAPIDKeys } from 'web-push'
import { emptyBook, initialBook } from '../src/data/seed'
import { pace, yearlyMiles } from '../src/data/plan'
import { chooseReminder, isPushEndpoint, nextReminder, type Sent } from '../src/data/reminders'
import { publicBook } from '../src/data/publicBook'
import { mutation, reminderRequest } from '../worker/schema'

/** Run the agent's daily check over a period and collect what it would send. */
function run(book = initialBook(), from = '2026-12-30', days = 365) {
  const sent: Sent = {}
  const messages: { date: string; kind: string; title: string }[] = []
  for (let day = 0; day < days; day++) {
    const date = new Date(Date.parse(from) + day * 86400000).toISOString().slice(0, 10)
    const found = chooseReminder(book, sent, date)
    if (!found) continue
    for (const key of found.keys) sent[key] = date
    messages.push({ date, kind: found.kind, title: found.title })
  }
  return messages
}

test('the agent finds the next service and gives a month and a week of notice', () => {
  const book = initialBook()
  assert.equal(chooseReminder(book, {}, '2026-12-30'), null)
  assert.deepEqual(nextReminder(book, {}, '2026-12-30'), {
    date: '2027-01-27',
    title: '120,000-mile service by Feb 26, 2027',
  })
  const service = run().filter((m) => m.kind === 'service')
  assert.deepEqual(
    service.slice(0, 2).map((m) => m.date),
    ['2027-01-27', '2027-02-19'],
  )
  // Without a new reading, yearly mileage still leads to the following stop.
  assert.deepEqual(
    service.slice(2, 4).map((m) => [m.date, m.title]),
    [
      ['2027-05-22', '126,000-mile service by Jun 21, 2027'],
      ['2027-06-14', '126,000-mile service by Jun 21, 2027'],
    ],
  )
  const first = chooseReminder(book, {}, '2027-01-27')!
  assert.match(first.body, /^Replace spark plugs and replace brake fluid\. \d more to check\./)
})

test('a stale odometer and overdue work repeat without daily noise', () => {
  const messages = run()
  assert.equal(messages.find((m) => m.kind === 'mileage')?.date, '2027-03-26')
  const due = messages.filter((m) => m.kind === 'due').map((m) => m.date)
  assert.equal(due[0], '2027-04-24')
  assert.ok(messages.length <= 24)
  // Logging the work stops its reminder.
  const book = initialBook()
  assert.equal(chooseReminder(book, {}, '2027-04-25')?.kind, 'due')
  book.entries.unshift({
    ...book.entries[1],
    id: crypto.randomUUID(),
    date: '2027-04-24',
    mileage: 121000,
    work: [{ part: 'airFilter', action: 'Replaced' }],
  })
  assert.notEqual(chooseReminder(book, {}, '2027-04-25')?.kind, 'due')
  assert.equal(nextReminder(emptyBook(), {}, '2026-12-30'), null)
})

test('a dated reading from Settings refreshes the pace', () => {
  const book = initialBook()
  assert.equal(yearlyMiles(pace(book, '2026-12-30')), 10000)
  book.settings.mileage = 121000
  assert.equal(pace(book, '2027-04-01').readDate, '2026-12-26')
  book.settings.mileageDate = '2027-03-30'
  const drive = pace(book, '2027-04-01')
  assert.equal(drive.readDate, '2027-03-30')
  assert.equal(drive.daily, (121000 - 113780) / 314)
  assert.notEqual(chooseReminder(book, {}, '2027-04-01')?.kind, 'mileage')
  const past = { ...book, settings: { ...book.settings, mileageDate: '2026-12-30' } }
  const saved = mutation.safeParse(JSON.parse(JSON.stringify({ ...publicBook(past), version: 1 })))
  assert.equal(saved.data?.settings.mileageDate, '2026-12-30')
})

test('only browser push services can be contacted', () => {
  for (const url of [
    'https://fcm.googleapis.com/fcm/send/abc',
    'https://web.push.apple.com/abc',
    'https://updates.push.services.mozilla.com/wpush/v2/abc',
    'https://wns2-by3p.notify.windows.com/w/?token=abc',
  ])
    assert.ok(isPushEndpoint(url), url)
  for (const url of [
    'http://fcm.googleapis.com/x',
    'https://fcm.googleapis.com.example.com/x',
    'https://evilpush.apple.com/x',
    'https://fcm.googleapis.com:8443/x',
    'https://user@fcm.googleapis.com/x',
    'https://localhost/x',
    'nonsense',
  ])
    assert.equal(isPushEndpoint(url), false, url)
  assert.equal(reminderRequest.safeParse({ endpoint: 'https://example.com' }).success, false)
  assert.equal(reminderRequest.safeParse({}).success, true)
})

test('a push can be read by the subscribed browser alone', () => {
  // Decrypt as a browser would, following RFC 8291.
  const browser = createECDH('prime256v1')
  const publicKey = browser.generateKeys()
  const auth = randomBytes(16)
  const vapid = generateVAPIDKeys()
  const { body, headers } = generateRequestDetails(
    {
      endpoint: 'https://fcm.googleapis.com/fcm/send/abc',
      keys: { p256dh: publicKey.toString('base64url'), auth: auth.toString('base64url') },
    },
    'Forester',
    { vapidDetails: { subject: 'https://example.com', ...vapid } },
  )
  assert.match(String(headers.Authorization), /^vapid t=/)
  const data = body as Buffer
  const hmac = (key: Buffer, ...parts: (Buffer | string)[]) => {
    const h = createHmac('sha256', key)
    for (const part of parts) h.update(part)
    return h.digest()
  }
  const salt = data.subarray(0, 16)
  const server = data.subarray(21, 21 + data[20])
  const secret = hmac(
    hmac(auth, browser.computeSecret(server)),
    Buffer.from('WebPush: info\0'),
    publicKey,
    server,
    Buffer.from([1]),
  )
  const base = hmac(salt, secret)
  const key = hmac(base, 'Content-Encoding: aes128gcm\0\x01').subarray(0, 16)
  const nonce = hmac(base, 'Content-Encoding: nonce\0\x01').subarray(0, 12)
  const sealed = data.subarray(21 + data[20])
  const cipher = createDecipheriv('aes-128-gcm', key, nonce)
  cipher.setAuthTag(sealed.subarray(-16))
  const text = Buffer.concat([cipher.update(sealed.subarray(0, -16)), cipher.final()])
  assert.equal(text.toString().replace(/\x02\0*$/, ''), 'Forester')
})
