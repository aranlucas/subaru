import { useState } from 'react'
import { Check, Download, RotateCcw, Upload, KeyRound, LogOut } from 'lucide-react'
import { conditions, manual, booklet, specifications, type Condition } from '../data/catalog'
import { latestMileage, mileage, today, type Book, type Settings } from '../data/maintenance'
import { finishes, factoryFinish, type Paint } from '../data/finish'
import { download, emptyBook, initialBook, makeBackup, restoreBackup } from '../data/store'
import { Modal, External, failure, type Context, type ModalState } from './common'

const tabs = [
  ['vehicle', 'Vehicle'],
  ['model', '3D model'],
  ['driving', 'Driving'],
  ['backup', 'Data'],
] as const
type Section = (typeof tabs)[number][0]
export function SettingsDialog({ book, actions, section = 'vehicle' }: Context & { section?: Section }) {
  const [tab, setTab] = useState(section)
  const publicView = actions.backend === 'cloud'
  const maySave = actions.owner || tab === 'model'
  const [values, set] = useState(book.settings)
  const [message, notify] = useState('')
  const [working, wait] = useState(false)
  const [backup, setBackup] = useState<Book | null>(null)
  const patch = (v: Partial<Settings>) => set((s) => ({ ...s, ...v }))
  const latest = latestMileage(book.entries)
  const lower = latest !== null && values.mileage !== null && values.mileage < latest
  async function transfer(file?: File) {
    try {
      wait(true)
      notify('')
      if (file) setBackup(await restoreBackup(file))
      else download(await makeBackup(book), 'Forester-roadbook-' + today() + '.zip')
    } catch (e) {
      notify(failure(e))
    } finally {
      wait(false)
    }
  }
  return (
    <Modal title="Settings" close={actions.close}>
      <div className="small-tabs settings-tabs">
        {tabs.map(([id, name]) => (
          <button key={id} aria-pressed={tab === id} onClick={() => setTab(id)}>
            {name}
          </button>
        ))}
      </div>
      <form
        onSubmit={(e) => {
          e.preventDefault()
          if (tab === 'backup' || lower || !maySave) return
          const mileageDate =
            values.mileage === book.settings.mileage
              ? values.mileageDate
              : values.mileage === null
                ? undefined
                : today()
          void actions.save({ ...book, settings: { ...values, mileageDate } }, 'Settings saved')
        }}
      >
        <div className="modal-body">
          {tab === 'vehicle' && (
            <>
              <div className="setting-car">
                <img alt="" src={'/model/forester.webp?v='+import.meta.env.VITE_FORESTER_ASSET} />
                <div>
                  <h3>2020 Subaru Forester</h3>
                  <p>Base Plus · EyeSight · AWD</p>
                  <p>2.5L BOXER · Lineartronic CVT</p>
                </div>
              </div>
              <label>
                Current mileage
                <input
                  disabled={!actions.owner}
                  type="number"
                  min="0"
                  max="9999999"
                  inputMode="numeric"
                  placeholder={latest === null ? 'Enter miles' : String(latest)}
                  value={values.mileage ?? ''}
                  onChange={(e) => patch({ mileage: e.target.value === '' ? null : +e.target.value })}
                />
                <small>
                  {latest === null
                    ? 'Optional odometer reading'
                    : 'Highest recorded mileage · ' +
                      mileage(latest) +
                      '. Leave blank to follow the service log.'}
                </small>
              </label>
              {lower && (
                <p className="error-copy">
                  This is below the highest logged mileage. Verify that entry first.
                </p>
              )}
              <label>
                Original in-service date
                <input
                  disabled={!actions.owner}
                  type="date"
                  min="1900-01-01"
                  max={today()}
                  value={values.startDate}
                  onChange={(e) => patch({ startDate: e.target.value })}
                />
                <small>
                  Optional. Use the original delivery date to check the first time-based intervals.
                </small>
              </label>
              <div className="references">
                <External href={specifications}>Specs</External>
                <External href={manual()}>Manual</External>
                <External href={booklet()}>Schedule</External>
              </div>
            </>
          )}
          {tab === 'model' && (
            <>
              <div>
                <h3>Paint</h3>
                <p className="small">{values.paint}</p>
              </div>
              <div className="paints">
                {(Object.keys(finishes) as Paint[]).map((name) => (
                  <button
                    type="button"
                    key={name}
                    style={{ backgroundColor: finishes[name] }}
                    title={name}
                    aria-label={name}
                    aria-pressed={values.paint === name}
                    onClick={() => patch({ paint: name })}
                  >
                    {values.paint === name && <Check />}
                  </button>
                ))}
              </div>
              <label>
                Wheel design
                <select value={values.wheelDesign??'Covers'} onChange={e => patch({wheelDesign:e.target.value as Settings['wheelDesign']})}>
                  <option value="Covers">17″ steel with wheel covers</option>
                  <option value="Alloy">17″ split-spoke alloy</option>
                </select>
              </label>
              <label>
                Wheel finish
                <select
                  value={values.wheels}
                  onChange={(e) => patch({ wheels: e.target.value as Settings['wheels'] })}
                >
                  <option>Silver</option>
                  <option>Graphite</option>
                  <option>Black</option>
                </select>
              </label>
              <label>
                Window tint
                <input
                  type="range"
                  min="0"
                  max="100"
                  value={values.tint}
                  onChange={(e) => patch({ tint: +e.target.value })}
                />
              </label>
              <label className="checkbox">
                <input
                  type="checkbox"
                  checked={values.lamps}
                  onChange={(e) => patch({ lamps: e.target.checked })}
                />
                Headlights on
              </label>
              <label className="checkbox">
                <input
                  type="checkbox"
                  checked={!!values.rails}
                  onChange={(e) => patch({ rails: e.target.checked })}
                />
                Raised roof rails
              </label>
              <button className="link" type="button" onClick={() => patch(factoryFinish)}>
                <RotateCcw />
                Restore factory appearance
              </button>
            </>
          )}
          {tab === 'driving' && (
            <>
              <div>
                <h3>Driving conditions</h3>
                <p className="small">
                  Select conditions that apply regularly. Roadbook adjusts affected intervals using
                  Subaru’s <External href={booklet(29)}>severe-use notes</External>.
                </p>
              </div>
              {(Object.keys(conditions) as Condition[]).map((key) => (
                <label className="checkbox" key={key}>
                  <input
                    type="checkbox"
                    disabled={!actions.owner}
                    checked={values.use.includes(key)}
                    onChange={(e) =>
                      patch({
                        use: e.target.checked
                          ? [...values.use, key]
                          : values.use.filter((k) => k !== key),
                      })
                    }
                  />
                  {conditions[key]}
                </label>
              ))}
              <p className="small">
                Dusty conditions call for more frequent air-filter checks without a fixed shorter
                interval.
              </p>
            </>
          )}
          {tab === 'backup' && (
            <>
              <div>
                <h3>
                  {actions.backend === 'browser'
                    ? 'Browser storage'
                    : publicView
                      ? 'Cloudflare · SQLite'
                      : 'Local SQLite'}
                </h3>
                <p className="small">
                  {publicView
                    ? 'Service entries, mileage, costs, notes and settings are public on this site. ' +
                      (actions.owner ? 'You can edit this log.' : 'You have view-only access.')
                    : actions.backend === 'browser'
                      ? 'This book stays in this browser on this device.'
                      : 'This book is saved in the local development database.'}
                </p>
              </div>
              {publicView &&
                (actions.owner ? (
                  <button
                    className="link"
                    type="button"
                    onClick={() => actions.authenticate().catch((e) => notify(failure(e)))}
                  >
                    <LogOut />
                    Sign out of editing
                  </button>
                ) : (
                  <button
                    className="link"
                    type="button"
                    onClick={() => actions.dialog({ name: 'access' })}
                  >
                    <KeyRound />
                    Enable editing
                  </button>
                ))}
              <div>
                <h3>Backup</h3>
                <p className="small">
                  Original uploads stay in this browser. The backup ZIP includes those files and the
                  current log. Keep it private.
                </p>
              </div>
              <div className="buttons">
                <button
                  type="button"
                  className="secondary"
                  disabled={working}
                  onClick={() => transfer()}
                >
                  <Download />
                  Download backup
                </button>
                {actions.owner && (
                  <label className="secondary file-button">
                    <Upload />
                    Restore ZIP
                    <input
                      type="file"
                      disabled={working}
                      accept=".zip"
                      onChange={(e) => {
                        const file = e.target.files?.[0]
                        if (file) void transfer(file)
                        e.target.value = ''
                      }}
                    />
                  </label>
                )}
              </div>
              {actions.owner && (
                <div className="buttons">
                  <button type="button" className="link" onClick={() => setBackup(initialBook())}>
                    Restore included history
                  </button>
                  <button type="button" className="delete" onClick={() => setBackup(emptyBook())}>
                    Start empty
                  </button>
                </div>
              )}
              {backup && (
                <div className="callout">
                  <b>Replace the {publicView ? 'public ' : ' '}service log?</b>
                  <p>
                    This will replace the current book with {backup.entries.length} records and{' '}
                    {backup.reports.length} reports. Unsaved changes will be lost.
                  </p>
                  <div className="buttons">
                    <button type="button" onClick={() => setBackup(null)}>
                      Cancel
                    </button>
                    <button
                      type="button"
                      className="delete"
                      disabled={actions.busy}
                      onClick={() => actions.save(backup, 'Service log replaced')}
                    >
                      Replace data
                    </button>
                  </div>
                </div>
              )}
              {message && (
                <p role="alert" className="error-copy">
                  {message}
                </p>
              )}
            </>
          )}
        </div>
        <div className="modal-foot">
          <button type="button" className="secondary" onClick={actions.close}>
            {tab === 'backup' ? 'Close' : 'Cancel'}
          </button>
          {tab !== 'backup' &&
            (maySave ? (
              <button type="submit" className="primary" disabled={actions.busy || lower}>
                {actions.owner ? 'Save settings' : 'Apply to this tab'}
              </button>
            ) : (
              <button
                type="button"
                className="primary"
                onClick={() => actions.dialog({ name: 'access' })}
              >
                Enable editing
              </button>
            ))}
        </div>
      </form>
    </Modal>
  )
}

const labels = {
  tires: 'Tire details',
  registration: 'Registration',
  value: 'Trade-in estimate',
  recalls: 'Recall status',
}
export function Tracker({
  book,
  actions,
  field,
}: Context & { field: Extract<ModalState, { name: 'tracking' }>['field'] }) {
  const [d, set] = useState<NonNullable<Settings['dashboard']>>(
    () => book.settings.dashboard ?? { tireName: '', tireSize: '', asOf: today() },
  )
  const tread = d.tread ?? [null, null, null, null]
  return (
    <Modal title={labels[field]} close={actions.close}>
      <form
        onSubmit={(e) => {
          e.preventDefault()
          void actions.save(
            { ...book, settings: { ...book.settings, dashboard: d } },
            'Dashboard updated',
          )
        }}
      >
        <div className="modal-body">
          {field === 'tires' && (
            <>
              <label>
                Tire brand and model
                <input value={d.tireName} onChange={(e) => set({ ...d, tireName: e.target.value })} />
              </label>
              <label>
                Sidewall size
                <input
                  value={d.tireSize}
                  placeholder="e.g. 225/60R17"
                  onChange={(e) => set({ ...d, tireSize: e.target.value })}
                />
              </label>
              <div>
                <h3>Tread depth</h3>
                <p className="small">
                  Enter each tire’s shallowest measured depth in 32nds of an inch. Leave unmeasured tires
                  blank.
                </p>
              </div>
              <div className="form-grid">
                {['Front left', 'Front right', 'Rear left', 'Rear right'].map((name, i) => (
                  <label key={name}>
                    {name}
                    <input
                      type="number"
                      step=".1"
                      min="0"
                      max="32"
                      value={tread[i] ?? ''}
                      onChange={(e) =>
                        set({
                          ...d,
                          tread: tread.map((n, j) =>
                            i === j ? (e.target.value === '' ? null : +e.target.value) : n,
                          ),
                        })
                      }
                    />
                  </label>
                ))}
              </div>
            </>
          )}
          {field === 'registration' && (
            <>
              <label>
                Expiration date
                <input
                  type="date"
                  value={d.registration ?? ''}
                  onChange={(e) => set({ ...d, registration: e.target.value })}
                />
              </label>
              <button
                type="button"
                className="link"
                onClick={() => actions.dialog({ name: 'entry', registration: true })}
              >
                Log a renewal
              </button>
            </>
          )}
          {field === 'value' && (
            <label>
              Estimated trade-in value ($)
              <input
                type="number"
                min="0"
                max="999999"
                value={d.tradeIn ?? ''}
                onChange={(e) =>
                  set({ ...d, tradeIn: e.target.value === '' ? undefined : +e.target.value })
                }
              />
              <small>This is an estimate pending inspection.</small>
            </label>
          )}
          {field === 'recalls' && (
            <>
              <External href="https://www.nhtsa.gov/recalls">Look up current recalls at NHTSA</External>
              <label>
                Open recalls
                <input
                  type="number"
                  min="0"
                  max="999"
                  value={d.recalls ?? ''}
                  onChange={(e) =>
                    set({ ...d, recalls: e.target.value === '' ? undefined : +e.target.value })
                  }
                />
              </label>
            </>
          )}
          {(field === 'recalls' || field === 'value') && (
            <label>
              Date checked
              <input
                required
                type="date"
                value={(field === 'value' ? d.valueDate : d.recallDate) ?? d.asOf}
                max={today()}
                onChange={(e) =>
                  set({ ...d, [field === 'value' ? 'valueDate' : 'recallDate']: e.target.value })
                }
              />
            </label>
          )}
        </div>
        <div className="modal-foot">
          <button type="button" className="secondary" onClick={actions.close}>
            Cancel
          </button>
          <button className="primary" disabled={actions.busy}>
            Save details
          </button>
        </div>
      </form>
    </Modal>
  )
}
