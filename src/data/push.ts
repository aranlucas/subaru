import { api } from './store'
import type { ReminderStatus } from './reminders'

export const pushSupported = () =>
  'serviceWorker' in navigator && 'PushManager' in window && 'Notification' in window
/** iPhone and iPad offer push only to a site opened from the Home Screen. */
export const needsHomeScreen = () =>
  !pushSupported() && /iPhone|iPad|Macintosh/.test(navigator.userAgent) && navigator.maxTouchPoints > 1

async function subscription() {
  const registration = await navigator.serviceWorker.getRegistration('/')
  return (await registration?.pushManager.getSubscription()) ?? null
}
const send = (action: 'status' | 'enable' | 'disable' | 'test', body: object = {}) =>
  api<ReminderStatus>('reminders/' + action, body)

export async function reminderStatus() {
  const current = pushSupported() ? await subscription() : null
  return send('status', current ? { endpoint: current.endpoint } : {})
}
export async function enableReminders(publicKey: string) {
  // Ask first: browsers may ignore a prompt that follows slower work.
  if ((await Notification.requestPermission()) !== 'granted')
    throw new Error('Notifications are blocked. Allow them for this site in your browser settings.')
  await navigator.serviceWorker.register('/sw.js')
  const registration = await navigator.serviceWorker.ready
  const options = { userVisibleOnly: true, applicationServerKey: publicKey }
  let current: PushSubscription
  try {
    current = await registration.pushManager.subscribe(options)
  } catch (error) {
    // A subscription made with an older server key has to be replaced.
    const old = await registration.pushManager.getSubscription()
    if (!old) throw error
    await old.unsubscribe()
    current = await registration.pushManager.subscribe(options)
  }
  const { endpoint, keys } = current.toJSON()
  return send('enable', { endpoint, keys })
}
export async function disableReminders() {
  const current = await subscription()
  if (!current) return send('status')
  const status = await send('disable', { endpoint: current.endpoint })
  await current.unsubscribe()
  return status
}
export async function testReminder() {
  const current = await subscription()
  if (!current) throw new Error('Turn reminders on in this browser first.')
  await send('test', { endpoint: current.endpoint })
}
