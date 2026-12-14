// public/sw.js

const SW_VERSION = "2026-08-13-v1";
const CACHE_ALLOWLIST = [`wordly-cache-${SW_VERSION}`];

self.addEventListener("install", (event) => {
  console.log("SW installing:", SW_VERSION);
  self.skipWaiting(); // force activate
});

self.addEventListener("activate", (event) => {
  console.log("SW activating:", SW_VERSION);

  event.waitUntil(
    Promise.all([
      // take control immediately
      self.clients.claim(),

      // delete old caches
      caches.keys().then((keys) =>
        Promise.all(
          keys.map((key) => {
            if (!CACHE_ALLOWLIST.includes(key)) {
              return caches.delete(key);
            }
          })
        )
      ),
    ])
  );
});

self.addEventListener("notificationclick", (event) => {
  event.notification.close();
  let urlToOpen = "https://wordly.quizard.live";

  if (event.notification?.data?.redirectPath) {
    urlToOpen = event.notification.data.redirectPath;
  }

  event.waitUntil(self.clients.openWindow(urlToOpen));
});
