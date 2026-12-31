import { Agent } from 'agents'
import { generateRequestDetails, generateVAPIDKeys } from 'web-push'
import { chooseReminder, nextReminder, type ReminderStatus, type Sent } from '../src/data/reminders'
import { pace, yearlyMiles } from '../src/data/plan'
import type { Book } from '../src/data/maintenance'
import { ledger } from './database'
import type { Env } from './env'

export type Device = { endpoint: string; keys: { p256dh: string; auth: string } }
type Message = { title: string; body: string; path: string; tag: string }
const contact = 'https://subaru.lucasarango.space'
// 17:00 UTC is 9 or 10 in the morning in Seattle.
const daily = '0 17 * * *'
const maxDevices = 10

/** Wakes once a day, reads the current log and sends at most one reminder.
 * Subscriptions and keys live in SQLite because agent state reaches clients. */
export class ReminderAgent extends Agent<Env> {
  async onStart() {
    this
      .sql`CREATE TABLE IF NOT EXISTS push_keys (id INTEGER PRIMARY KEY CHECK (id = 1), public TEXT NOT NULL, private TEXT NOT NULL)`
    this
      .sql`CREATE TABLE IF NOT EXISTS push_devices (endpoint TEXT PRIMARY KEY, p256dh TEXT NOT NULL, auth TEXT NOT NULL)`
    this
      .sql`CREATE TABLE IF NOT EXISTS reminders_sent (key TEXT PRIMARY KEY, day TEXT NOT NULL, title TEXT NOT NULL)`
    // Cron schedules are idempotent. This also restores one after an upgrade.
    if (this.devices().length) await this.schedule(daily, 'check')
  }

  private devices(): Device[] {
    return this.sql<{ endpoint: string; p256dh: string; auth: string }>`SELECT * FROM push_devices`.map(
      ({ endpoint, p256dh, auth }) => ({ endpoint, keys: { p256dh, auth } }),
    )
  }
  private keys() {
    const [saved] = this.sql<{ public: string; private: string }>`SELECT public, private FROM push_keys`
    if (saved) return saved
    const made = generateVAPIDKeys()
    this
      .sql`INSERT INTO push_keys(id, public, private) VALUES (1, ${made.publicKey}, ${made.privateKey})`
    return { public: made.publicKey, private: made.privateKey }
  }
  private sent(): Sent {
    return Object.fromEntries(
      this.sql<{ key: string; day: string }>`SELECT key, day FROM reminders_sent`.map((r) => [
        r.key,
        r.day,
      ]),
    )
  }
  private async book(): Promise<Book> {
    const { settings, entries } = await ledger(this.ctx).snapshot()
    return { settings, entries, reports: [] }
  }

  async status(endpoint?: string): Promise<ReminderStatus> {
    const devices = this.devices()
    const book = await this.book()
    const [last] = this.sql<{ day: string; title: string }>`
      SELECT day, title FROM reminders_sent ORDER BY day DESC LIMIT 1`
    return {
      publicKey: this.keys().public,
      devices: devices.length,
      enabled: devices.some((d) => d.endpoint === endpoint),
      yearly: yearlyMiles(pace(book)),
      next: devices.length ? nextReminder(book, this.sent()) : null,
      last: last ? { date: last.day, title: last.title } : null,
    }
  }

  async enable({ endpoint, keys }: Device) {
    const known = this.devices()
    if (known.length >= maxDevices && !known.some((d) => d.endpoint === endpoint)) return null
    this
      .sql`INSERT OR REPLACE INTO push_devices(endpoint, p256dh, auth) VALUES (${endpoint}, ${keys.p256dh}, ${keys.auth})`
    await this.schedule(daily, 'check')
    return this.status(endpoint)
  }

  async disable(endpoint: string) {
    this.remove(endpoint)
    await this.rest()
    return this.status(endpoint)
  }
  private remove(endpoint: string) {
    this.sql`DELETE FROM push_devices WHERE endpoint = ${endpoint}`
  }
  /** Stop waking when nobody is listening. */
  private async rest() {
    if (this.devices().length) return
    for (const task of await this.listSchedules()) await this.cancelSchedule(task.id)
  }

  // The runtime reserves the name “test” for a Worker handler.
  async sendTest(endpoint: string) {
    const device = this.devices().find((d) => d.endpoint === endpoint)
    if (!device) return false
    const next = nextReminder(await this.book(), this.sent())
    return this.deliver(device, {
      title: 'Forester reminders are on',
      body: next ? 'Next: ' + next.title : 'Nothing is coming up yet.',
      path: '/#plan',
      tag: 'test-' + Date.now(),
    })
  }

  /** The scheduled task. Record a reminder only once a push service accepts it,
   * so an outage is retried on the next daily run. */
  async check() {
    const reminder = chooseReminder(await this.book(), this.sent())
    if (!reminder) return false
    const { keys, title, body, path } = reminder
    const results = await Promise.all(
      this.devices().map((device) => this.deliver(device, { title, body, path, tag: keys[0] })),
    )
    await this.rest()
    if (!results.some(Boolean)) return false
    const day = new Date().toISOString().slice(0, 10)
    for (const key of keys)
      this.sql`INSERT OR REPLACE INTO reminders_sent(key, day, title) VALUES (${key}, ${day}, ${title})`
    return true
  }

  private async deliver(device: Device, message: Message) {
    const { public: publicKey, private: privateKey } = this.keys()
    try {
      return await this.retry(
        async () => {
          const request = generateRequestDetails(device, JSON.stringify(message), {
            vapidDetails: { subject: contact, publicKey, privateKey },
            TTL: 3 * 86400,
          })
          const response = await fetch(request.endpoint, {
            method: request.method,
            headers: request.headers as Record<string, string>,
            body: request.body,
            redirect: 'manual',
            signal: AbortSignal.timeout(10000),
          })
          await response.body?.cancel()
          if (response.status === 404 || response.status === 410) {
            // The browser or its owner ended this subscription.
            this.remove(device.endpoint)
            return false
          }
          if (response.status === 429 || response.status >= 500) throw new Error('PushUnavailable')
          if (!response.ok) console.warn('Reminder rejected', response.status)
          return response.ok
        },
        { maxAttempts: 3 },
      )
    } catch (error) {
      console.warn('Reminder not delivered', error instanceof Error ? error.message : 'Unknown')
      return false
    }
  }
}
