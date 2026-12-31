self.addEventListener("install", () => self.skipWaiting());
self.addEventListener("activate", (event) =>
  event.waitUntil(self.clients.claim()),
);
self.addEventListener("push", (event) => {
  const message = event.data?.json() || {};
  const note = message.notification || message.data || {};
  event.waitUntil(
    self.clients
      .matchAll({ type: "window" })
      .then((clients) =>
        Promise.all(clients.map((c) => c.postMessage("notice"))),
      ),
  );
  event.waitUntil(
    self.registration.showNotification(note.title || "Campus update", {
      body: note.body || "Open your campus notices for details.",
      icon: "/campus.svg",
      tag: message.messageId,
    }),
  );
});
self.addEventListener("notificationclick", (event) => {
  event.notification.close();
  event.waitUntil(self.clients.openWindow("/notifications"));
});
