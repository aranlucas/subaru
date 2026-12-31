import { useEffect, useState } from 'react'
import { Bell, BellOff, KeyRound } from 'lucide-react'
import { number, shortDate } from '../data/maintenance'
import {
  disableReminders,
  enableReminders,
  needsHomeScreen,
  pushSupported,
  reminderStatus,
  testReminder,
} from '../data/push'
import type { ReminderStatus } from '../data/reminders'
import { failure, type Context } from './common'

export default function Reminders({ book, actions }: Context) {
  const { owner, backend } = actions
  const available = owner && backend !== 'browser'
  const [status, setStatus] = useState<ReminderStatus>()
  const [message, setMessage] = useState('')
  const [busy, setBusy] = useState(false)
  useEffect(() => {
    if (!available) return
    let active = true
    reminderStatus()
      .then((s) => active && setStatus(s))
      .catch((e) => active && setMessage(failure(e)))
    return () => {
      active = false
    }
    // A saved visit or reading can move the next reminder.
  }, [available, book])
  // The browser-only build has no server to send from.
  if (backend === 'browser') return null
  const run = async (task: () => Promise<ReminderStatus | void>, done = '') => {
    setBusy(true)
    setMessage('')
    try {
      const next = await task()
      if (next) setStatus(next)
      setMessage(done)
    } catch (e) {
      setMessage(failure(e))
    } finally {
      setBusy(false)
    }
  }
  return (
    <section className="card">
      <div className="card-title">
        <h2>Reminders</h2>
        {status?.enabled && <span className="badge ok">On</span>}
      </div>
      <div className="desk-body">
        {!owner ? (
          <>
            <p className="small">The owner can get a notification before each service is due.</p>
            <button className="link" onClick={() => actions.dialog({ name: 'access' })}>
              <KeyRound />
              Enable owner editing
            </button>
          </>
        ) : (
          <>
            {status?.next ? (
              <p className="reminder-next">
                <strong>{status.next.title}</strong>
                <small>
                  You’ll hear about this around {shortDate(status.next.date)}.
                  {status.yearly !== null && ' Based on about ' + number(status.yearly) + ' mi a year.'}
                </small>
              </p>
            ) : (
              <p className="small">
                Get a notification a month and a week before each service, when work is due, and when
                your mileage needs an update.
              </p>
            )}
            {status?.last && (
              <p className="small">
                Last sent {shortDate(status.last.date)}: {status.last.title}
              </p>
            )}
            {!pushSupported() ? (
              <p className="small">
                {needsHomeScreen()
                  ? 'On iPhone or iPad, use Share, then Add to Home Screen. Open Roadbook from there to turn these on.'
                  : 'This browser doesn’t support notifications.'}
              </p>
            ) : status?.enabled ? (
              <div className="desk-actions">
                <button
                  className="secondary"
                  disabled={busy}
                  onClick={() =>
                    void run(testReminder, 'Test sent. It should arrive in a few seconds.')
                  }
                >
                  <Bell />
                  Send a test
                </button>
                <button className="link" disabled={busy} onClick={() => void run(disableReminders)}>
                  <BellOff />
                  Turn off here
                </button>
              </div>
            ) : (
              <div className="desk-actions">
                <button
                  className="primary"
                  disabled={busy || !status}
                  onClick={() => void run(() => enableReminders(status!.publicKey))}
                >
                  <Bell />
                  Remind me on this device
                </button>
              </div>
            )}
          </>
        )}
        {message && (
          <p className="small" role="status">
            {message}
          </p>
        )}
      </div>
    </section>
  )
}
