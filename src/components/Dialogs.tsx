import { useState } from 'react'
import { Plus, Trash2, ChevronRight, Download, KeyRound, FileKey2 } from 'lucide-react'
import {
  type Action,
  type PartId,
  actions as workActions,
  defaultAction,
  partIds,
  parts,
} from '../data/catalog'
import {
  type Entry,
  type Work,
  today,
  historyKey,
  recordTitle,
  shortDate,
  mileage,
  dollars,
} from '../data/maintenance'
import { assumedReplacement } from '../data/carfax'
import { isEntry, download } from '../data/store'
import { Modal, PartOptions, failure, type Context, type ModalState } from './common'
import { SettingsDialog, Tracker } from './Settings'
import ImportReport from './ImportReport'

export default function Dialogs({ state, ...context }: Context & { state: ModalState }) {
  switch (state.name) {
    case 'access':
      return <OwnerAccess {...context} />
    case 'entry':
      if (!context.actions.owner && state.entry) return <ViewEntry {...context} entry={state.entry} />
      return <ServiceEditor {...context} state={state} />
    case 'import':
      return <ImportReport {...context} />
    case 'settings':
      return <SettingsDialog {...context} section={state.section} />
    case 'tracking':
      return <Tracker {...context} field={state.field} />
    case 'files':
      return <ReportList {...context} />
  }
}
function OwnerAccess({ actions }: Context) {
  const [error, warn] = useState('')
  const [busy, setBusy] = useState(false)
  const enable = async (file: File) => {
    try {
      setBusy(true)
      await actions.authenticate(file)
    } catch (e) {
      warn(failure(e))
      setBusy(false)
    }
  }
  return (
    <Modal title="Owner editing" close={actions.close}>
      <div className="modal-body">
        <div className="access-intro">
          <KeyRound />
          <div>
            <h3>Unlock the shared log</h3>
            <p className="small">
              Anyone with the site link can read the history. Only the owner can save changes or import
              visits.
            </p>
          </div>
        </div>
        <label className="drop-zone key-drop">
          <FileKey2 />
          <strong>{busy ? 'Checking key…' : 'Choose owner key'}</strong>
          <small>Select Owner.roadbook on this device</small>
          <input
            type="file"
            disabled={busy}
            accept=".roadbook"
            onChange={(e) => {
              const file = e.target.files?.[0]
              if (file) void enable(file)
              e.target.value = ''
            }}
          />
        </label>
        {error && (
          <p className="error-copy" role="alert">
            {error}
          </p>
        )}
        <p className="small">
          This browser stays signed in for 30 days. Sign out in Settings under Data.
        </p>
      </div>
      <div className="modal-foot">
        <button className="secondary" onClick={actions.close}>
          Stay in view mode
        </button>
      </div>
    </Modal>
  )
}

function ViewEntry({ entry, actions }: Context & { entry: Entry }) {
  return (
    <Modal title="Service record" close={actions.close}>
      <div className="modal-body">
        <div>
          <h3>{shortDate(entry.date)}</h3>
          <p className="small">
            {[entry.shop, mileage(entry.mileage), entry.cost === null ? '' : dollars(entry.cost)]
              .filter(Boolean)
              .join(' · ')}
          </p>
        </div>
        {entry.work.length > 0 && (
          <div className="record-work">
            {entry.work.map((w) => (
              <button key={w.part} onClick={() => actions.goto('vehicle', w.part)}>
                <span>{parts[w.part].name}</span>
                <small>{w.action}</small>
                <ChevronRight />
              </button>
            ))}
          </div>
        )}
        {entry.notes && <p className="record-notes">{entry.notes}</p>}
        <div className="source-note">
          {entry.page ? 'CARFAX Car Care · Page ' + entry.page : 'Owner record'}
        </div>
      </div>
      <div className="modal-foot">
        <button className="link" onClick={() => actions.dialog({ name: 'access' })}>
          <KeyRound />
          Enable editing
        </button>
        <button className="secondary" onClick={actions.close}>
          Close
        </button>
      </div>
    </Modal>
  )
}

export function Fields({ item, change }: { item: Entry; change: (item: Entry) => void }) {
  const patch = (changes: Partial<Entry>) => change({ ...item, ...changes })
  const selected = item.work.map((w) => w.part)
  const update = (index: number, work: Work) =>
    patch({ work: item.work.map((w, i) => (i === index ? work : w)) })
  const registration = item.kind === 'registration'
  return (
    <>
      <div className="form-grid">
        <label>
          Date
          <input
            required
            type="date"
            min="1900-01-01"
            max={today()}
            value={item.date}
            onChange={(e) => patch({ date: e.target.value })}
          />
        </label>
        <label>
          Odometer (mi)
          <input
            type="number"
            min="0"
            max="9999999"
            placeholder="Optional"
            inputMode="numeric"
            value={item.mileage ?? ''}
            onChange={(e) => patch({ mileage: e.target.value ? Number(e.target.value) : null })}
          />
        </label>
        <label>
          {registration ? 'Agency' : 'Shop or provider'}
          <input
            type="text"
            placeholder={registration ? 'Agency name' : 'Shop name or DIY'}
            value={item.shop}
            onChange={(e) => patch({ shop: e.target.value })}
          />
        </label>
        <label>
          Cost ($)
          <input
            inputMode="decimal"
            type="number"
            placeholder="Optional"
            step=".01"
            min="0"
            max="9999999.99"
            value={item.cost ?? ''}
            onChange={(e) => patch({ cost: e.target.value ? Number(e.target.value) : null })}
          />
        </label>
      </div>
      {!registration && (
        <fieldset className="work-fields">
          <legend>Work performed</legend>
          {item.work.map((work, i) => (
            <div className="work-line" key={i}>
              <select
                aria-label={'Part ' + (i + 1)}
                value={work.part}
                onChange={(e) => {
                  const part = e.target.value as PartId
                  update(i, { part, action: defaultAction(part) })
                }}
              >
                <PartOptions exclude={selected.filter((v) => v !== work.part)} />
              </select>
              <select
                aria-label={'Action ' + (i + 1)}
                value={work.action}
                onChange={(e) => update(i, { ...work, action: e.target.value as Action })}
              >
                {workActions.map((action) => (
                  <option key={action}>{action}</option>
                ))}
              </select>
              <button
                type="button"
                className="icon"
                aria-label={'Remove ' + parts[work.part].name}
                onClick={() => patch({ work: item.work.filter((_, idx) => i !== idx) })}
              >
                <Trash2 />
              </button>
            </div>
          ))}
          {item.work.length < partIds.length && (
            <button
              className="link"
              type="button"
              onClick={() => {
                const part = partIds.find((id) => !selected.includes(id))!
                patch({ work: [...item.work, { part, action: defaultAction(part) }] })
              }}
            >
              <Plus />
              Add part
            </button>
          )}
        </fieldset>
      )}
      <label>
        {registration ? 'Record details' : 'Notes'}
        <textarea
          placeholder="Details, measurements or receipt reference"
          rows={item.notes.length > 110 ? 5 : 3}
          value={item.notes}
          onChange={(e) => patch({ notes: e.target.value })}
        />
      </label>
      {assumedReplacement(item.notes) && (
        <p className="callout">
          “Replaced/cleaned” is counted as replaced per your preference. You can change the action above.
        </p>
      )}
    </>
  )
}

function ServiceEditor({
  book,
  actions,
  state,
}: Context & { state: Extract<ModalState, { name: 'entry' }> }) {
  const [entry, set] = useState<Entry>(() => {
    if (state.entry) return state.entry
    const part = state.part ?? 'oil'
    return {
      id: crypto.randomUUID(),
      date: today(),
      mileage: null,
      shop: '',
      cost: null,
      notes: '',
      work: state.registration ? [] : [{ part, action: state.action ?? defaultAction(part) }],
      kind: state.registration ? 'registration' : 'service',
    }
  })
  const [error, setError] = useState('')
  const [remove, setRemove] = useState(false)
  const [confirmed, setConfirmed] = useState(false)
  const report = book.reports.find((r) => r.id === entry.reportId)
  const rest = book.entries.filter((e) => e.id !== entry.id)
  const duplicate = rest.some((e) => historyKey(e) === historyKey(entry))
  const inconsistent =
    entry.mileage !== null &&
    rest.some(
      (e) =>
        e.mileage !== null &&
        ((e.date < entry.date && e.mileage > entry.mileage!) ||
          (e.date > entry.date && e.mileage < entry.mileage!)),
    )
  const needsReview = duplicate || inconsistent
  const save = () => {
    if (!isEntry(entry)) {
      setError('Add work or a description, and check the date, mileage and cost.')
      return
    }
    if (needsReview && !confirmed) {
      setConfirmed(true)
      return
    }
    void actions.save(
      { ...book, entries: [entry, ...rest] },
      state.entry ? 'Record updated' : 'Service saved',
    )
  }
  return (
    <Modal
      title={remove ? 'Delete this record?' : state.entry ? 'Edit record' : 'Log service'}
      close={actions.close}
    >
      {remove ? (
        <>
          <div className="modal-body">
            <p>
              {shortDate(entry.date)} · {recordTitle(entry)}
            </p>
            <p className="small">All maintenance reminders will be recalculated.</p>
          </div>
          <div className="modal-foot">
            <button className="secondary" onClick={() => setRemove(false)}>
              Cancel
            </button>
            <button
              className="primary danger"
              disabled={actions.busy}
              onClick={() => actions.save({ ...book, entries: rest }, 'Record deleted')}
            >
              Delete record
            </button>
          </div>
        </>
      ) : (
        <form
          onSubmit={(e) => {
            e.preventDefault()
            save()
          }}
        >
          <div className="modal-body">
            {report && (
              <div className="source-note">
                <span>
                  {report.name}
                  {entry.page ? ' · p. ' + entry.page : ''}
                </span>
                <button
                  type="button"
                  className="icon"
                  onClick={() => download(report.file, report.name)}
                  title="Download source"
                  aria-label="Download source"
                >
                  <Download />
                </button>
              </div>
            )}
            {!state.entry && (
              <div className="small-tabs">
                {(['service', 'registration'] as const).map((kind) => (
                  <button
                    key={kind}
                    type="button"
                    aria-pressed={entry.kind === kind}
                    onClick={() =>
                      set({ ...entry, kind, work: kind === 'registration' ? [] : entry.work })
                    }
                  >
                    {kind === 'service' ? 'Service' : 'Registration & title'}
                  </button>
                ))}
              </div>
            )}
            {actions.backend === 'cloud' && (
              <p className="small">
                Saved visit details are public. Leave vehicle identifiers and personal contact details
                out of your notes.
              </p>
            )}
            <Fields
              item={entry}
              change={(next) => {
                set(next)
                setError('')
                setConfirmed(false)
              }}
            />
            {needsReview && (
              <p className="callout">
                {duplicate
                  ? 'Another entry has the same date, mileage and work.'
                  : 'This mileage conflicts with another visit.'}{' '}
                Verify the details before saving.
              </p>
            )}
            {error && (
              <p className="error-copy" role="alert">
                {error}
              </p>
            )}
          </div>
          <div className="modal-foot">
            {state.entry && (
              <button type="button" className="delete" onClick={() => setRemove(true)}>
                <Trash2 />
                Delete
              </button>
            )}
            <button type="button" className="secondary" onClick={actions.close}>
              Cancel
            </button>
            <button type="submit" className="primary" disabled={actions.busy}>
              {confirmed ? 'Save anyway' : state.entry ? 'Save changes' : 'Save service'}
            </button>
          </div>
        </form>
      )}
    </Modal>
  )
}

function ReportList({ book, actions }: Context) {
  const [remove, setRemove] = useState('')
  return (
    <Modal title="Saved reports" close={actions.close}>
      <div className="modal-body">
        <p className="small">
          The built-in history is a text copy without vehicle identifiers. New uploads stay in this
          browser. Removing a file keeps its service entries.
        </p>
        {book.reports.map((report) => (
          <div className="report-row" key={report.id}>
            <div>
              <strong>{report.name}</strong>
              <small>Saved {shortDate(report.imported)}</small>
            </div>
            <button
              title="Download report"
              aria-label={'Download ' + report.name}
              className="icon"
              onClick={() => download(report.file, report.name)}
            >
              <Download />
            </button>
            {actions.owner && (
              <button className="icon" aria-label="Remove file" onClick={() => setRemove(report.id)}>
                <Trash2 />
              </button>
            )}
          </div>
        ))}
        {remove && (
          <div className="callout">
            <p>Remove the selected report?</p>
            <div className="buttons">
              <button onClick={() => setRemove('')}>Cancel</button>
              <button
                className="delete"
                onClick={() =>
                  actions.save(
                    {
                      ...book,
                      reports: book.reports.filter((r) => r.id !== remove),
                      entries: book.entries.map((e) =>
                        e.reportId === remove ? { ...e, reportId: undefined, page: undefined } : e,
                      ),
                    },
                    'Report removed',
                  )
                }
              >
                Remove file
              </button>
            </div>
          </div>
        )}
      </div>
      <div className="modal-foot">
        <button className="primary" onClick={() => actions.dialog({ name: 'import' })}>
          Import report
          <ChevronRight />
        </button>
      </div>
    </Modal>
  )
}
