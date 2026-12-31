import { useMemo, useState, type FormEvent } from 'react'
import { CalendarPlus, Check, Copy, Gauge, Plus, Receipt, Trash2, X } from 'lucide-react'
import { booklet, partInfo, type PartId } from '../data/catalog'
import {
  calendarEvent,
  jobFor,
  jobTitle,
  jobWork,
  maintenancePlan,
  suggestedJobs,
  yearlyMiles,
  type Job,
  type Status,
} from '../data/plan'
import {
  compareQuotes,
  haggleBells,
  quoteRequest,
  readQuotes,
  saveQuotes,
  type Quote,
  type RankedQuote,
} from '../data/quotes'
import { dollars, mileage, number, shortDate, today } from '../data/maintenance'
import { download } from '../data/store'
import Reminders from './Reminders'
import { External, PageHeading, PartOptions, type Context } from './common'

const labels: Record<Status, [string, string]> = {
  due: ['Due', 'soon'],
  verify: ['Verify', ''],
  covered: ['Not due', 'ok'],
}
const sameJob = (a: Job, b: Job) => a.id === b.id && a.action === b.action

type Props = Context & { part: PartId | null; ready: boolean }
export default function Plan(props: Props) {
  // Pick defaults from the saved log. The bundled history may be out of date.
  if (!props.ready)
    return (
      <main className="page">
        <PageHeading title="Maintenance plan" book={props.book} />
        <div className="page-content">
          <p className="small">Loading your service log…</p>
        </div>
      </main>
    )
  return <Planner {...props} />
}

function Planner({ book, actions, part }: Props) {
  const plan = useMemo(() => maintenancePlan(book), [book])
  const [miles, setMiles] = useState(plan.stops[0]?.miles)
  const stop = plan.stops.find((s) => s.miles === miles) ?? plan.stops[0]
  const [jobs, setJobs] = useState<Job[]>(() => (part ? [jobFor(part)] : suggestedJobs(plan.stops[0])))
  const toggle = (job: Job) =>
    setJobs((old) =>
      old.some((j) => sameJob(j, job)) ? old.filter((j) => !sameJob(j, job)) : [...old, job],
    )
  const event = stop && calendarEvent(stop)
  const { reading, estimate, readDate } = plan.pace
  const yearly = yearlyMiles(plan.pace)
  const elsewhere = plan.unverified.filter((i) => !stop?.items.some((s) => s.id === i.id))
  return (
    <main className="page">
      <PageHeading title="Maintenance plan" book={book}>
        <External href={booklet()}>Subaru schedule</External>
        <button className="secondary" onClick={() => actions.dialog({ name: 'settings' })}>
          <Gauge />
          Update mileage
        </button>
      </PageHeading>
      <div className="page-content plan-grid">
        <section className="plan-schedule">
          <p className="plan-pace">
            {reading === null ? (
              'Add an odometer reading to date these services.'
            ) : (
              <>
                {estimate !== null && estimate > reading && (
                  <>
                    About <b>{mileage(estimate)}</b> today.{' '}
                  </>
                )}
                {yearly !== null && (
                  <>
                    You drive around <b>{number(yearly)} mi a year</b>.{' '}
                  </>
                )}
                {readDate && <>Last dated reading was {shortDate(readDate)}.</>}
              </>
            )}
          </p>
          {plan.now.length > 0 && (
            <div className="milestone plan-now">
              <div>
                <strong>Due now</strong>
                <p>{plan.now.map(jobTitle).join(', ')}</p>
              </div>
              <button className="link" onClick={() => setJobs(plan.now)}>
                Quote this work
              </button>
            </div>
          )}
          <div className="plan-stops" role="group" aria-label="Service mileage">
            {plan.stops.map((s) => (
              <button
                key={s.miles}
                aria-pressed={s === stop}
                onClick={() => {
                  setMiles(s.miles)
                  setJobs(suggestedJobs(s))
                }}
              >
                <strong>{mileage(s.miles)}</strong>
                <small>{s.date ? 'Around ' + monthOf(s.date) : 'Date unknown'}</small>
              </button>
            ))}
          </div>
          {stop && (
            <div className="card">
              <div className="card-title">
                <div>
                  <h2>{number(stop.miles)}-mile service</h2>
                  {stop.by && (
                    <p className="small">
                      Book by {shortDate(stop.by)}
                      {stop.reason
                        ? '. First limit: ' + stop.reason.toLowerCase() + '.'
                        : ' at that rate.'}
                    </p>
                  )}
                </div>
                {event && (
                  <button
                    className="link"
                    onClick={() =>
                      download(
                        new Blob([event], { type: 'text/calendar' }),
                        'forester-' + stop.miles + '-mile-service.ics',
                      )
                    }
                  >
                    <CalendarPlus />
                    Add to calendar
                  </button>
                )}
              </div>
              {stop.items.map((item) => (
                <label className={'plan-item ' + item.status} key={item.id}>
                  <input
                    type="checkbox"
                    checked={jobs.some((j) => sameJob(j, item))}
                    onChange={() => toggle(item)}
                  />
                  <span>
                    <strong>{jobTitle(item)}</strong>
                    <small>{item.detail}</small>
                  </span>
                  <span className={'badge ' + labels[item.status][1]}>{labels[item.status][0]}</span>
                </label>
              ))}
            </div>
          )}
          {elsewhere.length > 0 && (
            <p className="footnote">
              Earlier intervals have also passed with no record for{' '}
              {elsewhere
                .map((i) => i.name.replace(/^[A-Z](?=[a-z])/, (c) => c.toLowerCase()))
                .join(', ')}
              . Look for receipts, or ask a shop to check.
            </p>
          )}
          <p className="footnote">
            Mileage stops come from the 2020 Subaru booklet
            {book.settings.use.length ? ', adjusted for your driving conditions' : ''}. Your log decides
            what is due at each one. Dates are estimates.
          </p>
        </section>
        <QuoteDesk book={book} actions={actions} jobs={jobs} toggle={toggle} />
      </div>
    </main>
  )
}
const monthOf = (date: string) =>
  new Date(date + 'T12:00:00').toLocaleDateString('en-US', { month: 'short', year: 'numeric' })

function QuoteDesk({
  book,
  jobs,
  toggle,
  actions,
}: Context & { jobs: Job[]; toggle: (job: Job) => void }) {
  const [town, setTown] = useState('')
  const [copied, setCopied] = useState('')
  const request = quoteRequest(jobs, town)
  const copy = async () => {
    if (!request.text) return
    try {
      await navigator.clipboard.writeText(request.text)
      setCopied(request.text)
    } catch {
      setCopied('failed')
    }
  }
  return (
    <div className="plan-desk">
      <Reminders book={book} actions={actions} />
      <section className="card">
        <div className="card-title">
          <h2>Get quotes</h2>
        </div>
        <div className="desk-body">
          <ul className="job-list">
            {jobs.map((job) => (
              <li key={job.id + job.action}>
                <details>
                  <summary>{jobTitle(job)}</summary>
                  {[...new Set(job.parts.map((id) => partInfo(id).shop))].map((tip) => (
                    <p className="small" key={tip}>
                      {tip}
                    </p>
                  ))}
                </details>
                <button
                  className="icon"
                  aria-label={'Remove ' + jobTitle(job)}
                  onClick={() => toggle(job)}
                >
                  <X />
                </button>
              </li>
            ))}
          </ul>
          <label>
            Add another service
            <select
              value=""
              onChange={(e) => {
                const job = jobFor(e.target.value as PartId)
                if (!jobs.some((j) => sameJob(j, job))) toggle(job)
              }}
            >
              <option value="">Choose a part</option>
              <PartOptions exclude={['washer', ...jobs.flatMap((j) => j.parts)]} />
            </select>
          </label>
          <label>
            Town or ZIP
            <input
              type="text"
              maxLength={60}
              autoComplete="off"
              placeholder="Optional"
              value={town}
              onChange={(e) => setTown(e.target.value)}
            />
          </label>
          {request.text ? (
            <blockquote>{request.text}</blockquote>
          ) : (
            <p className="error-copy" role="status">
              {request.problem}
            </p>
          )}
          <div className="desk-actions">
            <button className="primary" disabled={!request.text} onClick={() => void copy()}>
              {copied && copied === request.text ? <Check /> : <Copy />}
              {copied && copied === request.text ? 'Copied' : 'Copy request'}
            </button>
            <External href={haggleBells + '?mode=live'}>Open Haggle Bells</External>
          </div>
          <p className="small" role="status">
            {copied === 'failed'
              ? 'Copying was blocked. Select the request text and copy it.'
              : 'Paste it into a new request. You approve each call there. Prices in Practice mode are simulated.'}
          </p>
        </div>
      </section>
      <Quotes jobs={jobs} actions={actions} />
    </div>
  )
}

function Quotes({ jobs, actions }: { jobs: Job[]; actions: Context['actions'] }) {
  const [quotes, setQuotes] = useState(readQuotes)
  const [form, setForm] = useState({ shop: '', total: '', complete: false })
  const [error, setError] = useState('')
  const store = (next: Quote[]) => {
    setQuotes(next)
    setError(
      saveQuotes(next) ? '' : 'This browser couldn’t save your quotes. They will clear on reload.',
    )
  }
  const add = (e: FormEvent) => {
    e.preventDefault()
    const shop = form.shop.trim()
    const total = Number(form.total)
    if (!jobs.length) return setError('Choose the work this quote covers.')
    if (!shop || !(total > 0)) return setError('Enter the shop and its total.')
    const picked = jobs.map(({ id, name, action, parts }) => ({ id, name, action, parts }))
    store([
      ...quotes,
      { id: crypto.randomUUID(), shop, total, complete: form.complete, date: today(), jobs: picked },
    ])
    setForm({ shop: '', total: '', complete: false })
  }
  const note = (q: RankedQuote) =>
    q.issue ?? (q.extra ? dollars(q.extra) + ' more' : 'Lowest comparable total')
  return (
    <section className="card">
      <div className="card-title">
        <h2>Compare quotes</h2>
      </div>
      <div className="desk-body">
        {compareQuotes(quotes, jobs).map((q) => (
          <div className={'quote-row' + (q.issue ? ' muted' : '')} key={q.id}>
            <span>
              <strong>{q.shop}</strong>
              <small>
                {note(q)} · {shortDate(q.date)}
              </small>
              {q.issue === 'Different work' && <small>{q.jobs.map(jobTitle).join(', ')}</small>}
            </span>
            <b>{dollars(q.total)}</b>
            <button
              className="icon"
              aria-label={'Log service at ' + q.shop}
              title="Log this service"
              onClick={() =>
                actions.dialog({
                  name: 'entry',
                  draft: { shop: q.shop, cost: q.total, work: jobWork(q.jobs) },
                })
              }
            >
              <Receipt />
            </button>
            <button
              className="icon"
              aria-label={'Delete quote from ' + q.shop}
              title="Delete quote"
              onClick={() => store(quotes.filter((x) => x.id !== q.id))}
            >
              <Trash2 />
            </button>
          </div>
        ))}
        <form className="quote-form" onSubmit={add}>
          <label>
            Shop
            <input
              type="text"
              maxLength={80}
              value={form.shop}
              onChange={(e) => setForm({ ...form, shop: e.target.value })}
            />
          </label>
          <label>
            Total ($)
            <input
              type="number"
              min="0"
              step=".01"
              inputMode="decimal"
              value={form.total}
              onChange={(e) => setForm({ ...form, total: e.target.value })}
            />
          </label>
          <label className="quote-check">
            <input
              type="checkbox"
              checked={form.complete}
              onChange={(e) => setForm({ ...form, complete: e.target.checked })}
            />
            Covers all the work above, fees and tax
          </label>
          <button className="secondary">
            <Plus />
            Save quote
          </button>
        </form>
        {error && (
          <p className="error-copy" role="alert">
            {error}
          </p>
        )}
        <p className="small">Quotes stay in this browser and don’t appear in the shared log.</p>
      </div>
    </section>
  )
}
