import { useState } from 'react'
import { Check, ChevronDown, FileUp, LoaderCircle, ShieldCheck, Upload } from 'lucide-react'
import { parseCarfax, extractText, isPdf, assumedReplacement } from '../data/carfax'
import { type Entry, historyKey, recordTitle, shortDate, mileage, today } from '../data/maintenance'
import { isEntry } from '../data/store'
import { Modal, failure, type Context } from './common'
import { Fields } from './Dialogs'

type Review = { entry: Entry; include: boolean; excerpt: string }
const uid = () => crypto.randomUUID()
export default function ImportReport({ book, actions }: Context) {
  const [reportId] = useState(uid)
  const [mode, setMode] = useState<'upload' | 'paste'>('upload')
  const [source, setSource] = useState<File>()
  const [paste, setPaste] = useState('')
  const [visits, setVisits] = useState<Review[]>([])
  const [original, keepOriginal] = useState(true)
  const [problem, warn] = useState('')
  const [loading, wait] = useState(false)
  const [expanded, expand] = useState('')
  const matches = new Set(book.entries.map(historyKey))
  async function load(file: File) {
    warn('')
    wait(true)
    try {
      const lines = await extractText(file)
      const candidates = parseCarfax(lines)
      const seen = new Set(matches)
      const rows = candidates.map(({ key, excerpt, ...value }) => {
        const entry = { ...value, id: uid(), reportId }
        const reference = historyKey(entry)
        const include = !seen.has(reference) && isEntry(entry)
        seen.add(reference)
        return { entry, include, excerpt }
      })
      setVisits(rows)
      setSource(file)
      if (!rows.length)
        warn(
          'No dated services recognized. You can keep the original and enter visits manually. Scans may need a text copy.',
        )
    } catch (error) {
      warn(failure(error))
    } finally {
      wait(false)
    }
  }
  function patch(index: number, value: Partial<Review>) {
    setVisits((old) => old.map((row, i) => (index === i ? { ...row, ...value } : row)))
  }
  const selected = visits.filter((v) => v.include)
  const save = async () => {
    if (!source) return
    const entries = selected.map((v) =>
      original ? v.entry : { ...v.entry, reportId: undefined, page: undefined },
    )
    if (entries.some((e) => !isEntry(e))) {
      warn('Check the selected dates, work and mileage. A record needs a description or a part.')
      return
    }
    const report = {
      id: reportId,
      name: source.name,
      imported: today(),
      file: source.slice(0, source.size, isPdf(source) ? 'application/pdf' : 'text/plain'),
    }
    const saved = await actions.save(
      {
        ...book,
        entries: [...entries, ...book.entries],
        reports: original ? [report, ...book.reports] : book.reports,
      },
      entries.length ? entries.length + ' records imported' : 'Report saved',
    )
    if (saved) actions.goto('log')
  }
  return (
    <Modal title={source ? 'Review report' : 'Import CARFAX'} close={actions.close} wide={!!source}>
      {!source ? (
        <>
          <div className="modal-body">
            <div className="small-tabs">
              <button aria-pressed={mode === 'upload'} onClick={() => setMode('upload')}>
                Upload file
              </button>
              <button aria-pressed={mode === 'paste'} onClick={() => setMode('paste')}>
                Paste text
              </button>
            </div>
            {mode === 'upload' ? (
              <label
                className="drop-zone"
                onDragOver={(e) => e.preventDefault()}
                onDrop={(e) => {
                  e.preventDefault()
                  if (!loading && e.dataTransfer.files[0]) void load(e.dataTransfer.files[0])
                }}
              >
                {loading ? (
                  <>
                    <LoaderCircle />
                    Reading report…
                  </>
                ) : (
                  <>
                    <FileUp />
                    <strong>Choose a file or drop it here</strong>
                    <small>PDF, TXT or CSV · up to 30 MB</small>
                  </>
                )}
                <input
                  type="file"
                  accept=".pdf,.txt,.csv"
                  disabled={loading}
                  onChange={(e) => {
                    const f = e.target.files?.[0]
                    if (f) void load(f)
                    e.target.value = ''
                  }}
                />
              </label>
            ) : (
              <label>
                Service history
                <textarea
                  rows={8}
                  placeholder={'01/12/2024   58,000 mi\nOil and filter changed\nTires rotated'}
                  value={paste}
                  onChange={(e) => setPaste(e.target.value)}
                />
              </label>
            )}
            <p className="small">
              Use a CARFAX Car Care service history printout or a detailed report. Review dates, mileage
              and work before saving. The importer treats “replaced/cleaned” as replaced.
            </p>
            <p className="source-note">
              <ShieldCheck />
              Processed locally in this browser.
            </p>
            {problem && (
              <p className="error-copy" role="alert">
                {problem}
              </p>
            )}
          </div>
          <div className="modal-foot">
            <button className="secondary" onClick={actions.close}>
              Cancel
            </button>
            {mode === 'paste' && (
              <button
                disabled={loading || !paste.trim()}
                className="primary"
                onClick={() =>
                  load(new File([paste], 'Service history ' + today() + '.txt', { type: 'text/plain' }))
                }
              >
                Review records
              </button>
            )}
          </div>
        </>
      ) : (
        <>
          <div className="modal-body review">
            <p className="source-note">
              {source.name}
              <button
                className="link"
                onClick={() => {
                  setSource(undefined)
                  warn('')
                }}
              >
                Change file
              </button>
            </p>
            <div className="countline">
              <strong>
                {selected.length} of {visits.length} selected
              </strong>
              <button
                className="link"
                onClick={() =>
                  setVisits((rows) =>
                    rows.map((r) => ({
                      ...r,
                      include: !selected.length && !matches.has(historyKey(r.entry)),
                    })),
                  )
                }
              >
                {selected.length ? 'Deselect all' : 'Select new'}
              </button>
            </div>
            {actions.backend === 'cloud' && (
              <p className="callout">
                Selected visits and notes will be shared publicly. Review them for identifying details.
                The original file stays in this browser.
              </p>
            )}
            <div className="review-list">
              {visits.map(({ entry, include, excerpt }, i) => {
                const duplicate =
                  matches.has(historyKey(entry)) ||
                  visits.slice(0, i).some((v) => historyKey(v.entry) === historyKey(entry))
                return (
                  <div key={entry.id}>
                    <div className="review-row">
                      <input
                        type="checkbox"
                        aria-label={'Include ' + entry.date}
                        checked={include}
                        onChange={(e) => patch(i, { include: e.target.checked })}
                      />
                      <button
                        onClick={() => expand(expanded === entry.id ? '' : entry.id)}
                        aria-expanded={expanded === entry.id}
                      >
                        <span>
                          {shortDate(entry.date)}
                          <small>{mileage(entry.mileage)}</small>
                        </span>
                        <span>
                          {recordTitle(entry)}
                          <small>
                            {[
                              entry.shop,
                              duplicate ? 'Possible duplicate' : '',
                              assumedReplacement(entry.notes) ? 'Assumed replaced' : '',
                            ]
                              .filter(Boolean)
                              .join(' · ')}
                          </small>
                        </span>
                        <ChevronDown />
                      </button>
                    </div>
                    {expanded === entry.id && (
                      <div className="review-edit">
                        <pre>{excerpt}</pre>
                        <Fields item={entry} change={(next) => patch(i, { entry: next })} />
                      </div>
                    )}
                  </div>
                )
              })}
            </div>
            {problem && (
              <p className="callout" role="alert">
                {problem}
              </p>
            )}
            <label className="checkbox">
              <input
                type="checkbox"
                checked={original}
                onChange={(e) => keepOriginal(e.target.checked)}
              />
              Keep the original report in this browser
            </label>
          </div>
          <div className="modal-foot">
            <button className="secondary" onClick={actions.close}>
              Cancel
            </button>
            <button
              className="primary"
              onClick={save}
              disabled={actions.busy || (!original && !selected.length)}
            >
              {selected.length ? (
                <>
                  <Check />
                  Import {selected.length} records
                </>
              ) : (
                <>
                  <Upload />
                  Save file only
                </>
              )}
            </button>
          </div>
        </>
      )}
    </Modal>
  )
}
