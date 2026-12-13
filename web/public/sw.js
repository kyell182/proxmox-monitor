// Shows the notifications the monitor pushes. Nothing is cached: old figures would only mislead.
self.addEventListener('push', (event) => {
  const message = event.data?.json() ?? {}
  event.waitUntil(self.registration.showNotification(message.title ?? 'Proxmox Monitor', { body: message.body, icon: '/icon-192.png' }))
})

self.addEventListener('notificationclick', (event) => {
  event.notification.close()
  event.waitUntil(
    self.clients.matchAll({ type: 'window' }).then((windows) => (windows[0] ? windows[0].focus() : self.clients.openWindow('/'))),
  )
})
