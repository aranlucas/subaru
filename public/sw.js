// Shows maintenance reminders. It does not cache or intercept any requests.
self.addEventListener('push', (event) => {
  const { title, body, path, tag } = event.data?.json() ?? {}
  event.waitUntil(
    self.registration.showNotification(title || 'Forester maintenance', {
      body,
      tag,
      // A repeat should alert again, not quietly replace the old one.
      renotify: !!tag,
      icon: '/icon-192.png',
      data: { path },
    }),
  )
})
self.addEventListener('notificationclick', (event) => {
  event.notification.close()
  const url = new URL(event.notification.data?.path || '/#plan', self.location.origin)
  event.waitUntil(
    self.clients.matchAll({ type: 'window', includeUncontrolled: true }).then(async (windows) => {
      const open = windows[0]
      if (!open) return self.clients.openWindow(url.href)
      await open.focus()
      open.postMessage({ hash: url.hash })
    }),
  )
})
