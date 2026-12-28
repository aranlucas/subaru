import { DurableObject } from 'cloudflare:workers'
import { initialBook } from '../src/data/seed'
import { publicBook, checkPublicBook, type PublicBook } from '../src/data/publicBook'
import type { Entry, Settings } from '../src/data/maintenance'
import { searchHistory } from '../src/data/historySearch'
import type { PartId } from '../src/data/catalog'
import type { Env } from './env'
import schema from '../migrations/0001_service_log.sql?raw'

/** One SQLite database per preview. The chat agent can only request a
 * structured lookup. Neither SQL nor a mutation is ever exposed as an AI tool. */
export class RoadbookLedger extends DurableObject<Env> {
  private readonly sql: SqlStorage
  constructor(ctx: DurableObjectState, env: Env) {
    super(ctx, env)
    this.sql = ctx.storage.sql
    ctx.storage.transactionSync(() => {
      this.sql.exec(schema)
      if (!this.sql.exec('SELECT 1 FROM vehicle').toArray().length) {
        this.write(publicBook(initialBook()), 1)
      }
    })
  }

  private write(book: PublicBook, version: number) {
    checkPublicBook(book)
    this.sql.exec(
      `INSERT OR REPLACE INTO vehicle(id,revision,settings) VALUES(1,?,?)`,
      version,
      JSON.stringify(book.settings),
    )
    this.sql.exec('DELETE FROM visits')
    this.sql.exec(
      `INSERT INTO visits(id,service_date,mileage,record)
      SELECT json_extract(value,'$.id'),json_extract(value,'$.date'),json_extract(value,'$.mileage'),value FROM json_each(?)`,
      JSON.stringify(book.entries),
    )
  }

  save(book: PublicBook, version: number) {
    return this.ctx.storage.transactionSync(() => {
      if (this.sql.exec('SELECT revision FROM vehicle WHERE id=1').one().revision !== version)
        return null
      this.write(book, version + 1)
      return version + 1
    })
  }

  snapshot() {
    const state = this.sql
      .exec<{ settings: string; revision: number }>('SELECT settings,revision FROM vehicle WHERE id=1')
      .one()
    const visits = this.sql.exec<{ record: string }>(
      'SELECT record FROM visits ORDER BY service_date DESC,mileage DESC',
    )
    return {
      settings: JSON.parse(state.settings) as Settings,
      version: state.revision,
      entries: visits.toArray().map((row) => JSON.parse(row.record) as Entry),
    }
  }

  lookup(question: string, hint?: PartId) {
    const { settings, entries, version } = this.snapshot()
    return { ...searchHistory({ settings, entries, reports: [] }, question, 'SQLite', hint), version }
  }

  // Bound the cost across all browser sessions, including anonymous ones.
  allowInference() {
    const day = new Date().toISOString().slice(0, 10)
    this.sql.exec('DELETE FROM chat_usage WHERE day < ?', day)
    return !!this.sql
      .exec(
        `INSERT INTO chat_usage(day,requests) VALUES(?,1)
      ON CONFLICT(day) DO UPDATE SET requests=requests+1 WHERE requests<65 RETURNING requests`,
        day,
      )
      .toArray().length
  }

  createSession(digest: string, expires: number) {
    this.sql.exec('DELETE FROM owner_sessions WHERE expires<=?', Date.now())
    this.sql.exec('INSERT INTO owner_sessions(digest,expires) VALUES (?,?)', digest, expires)
  }
  hasSession(digest: string) {
    return (
      this.sql
        .exec('SELECT 1 FROM owner_sessions WHERE digest=? AND expires>?', digest, Date.now())
        .toArray().length === 1
    )
  }
  revoke(digest: string) {
    this.sql.exec('DELETE FROM owner_sessions WHERE digest=?', digest)
  }
}

export function ledger(ctx: { exports: Cloudflare.Exports }) {
  return ctx.exports.RoadbookLedger.getByName('forester')
}
