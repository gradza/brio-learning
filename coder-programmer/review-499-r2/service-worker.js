// Service worker: precache app shell minimal + offline fallback navigasi.
const CACHE = "app-shell-v1";
const APP_SHELL = ["./", "./index.html", "./offline.html", "./styles.css", "./app.js"];

self.addEventListener("install", (event) => {
  event.waitUntil(
    caches.open(CACHE).then((cache) => cache.addAll(APP_SHELL))
  );
  self.skipWaiting();
});

self.addEventListener("activate", (event) => {
  event.waitUntil(
    caches.keys().then((keys) =>
      Promise.all(keys.filter((k) => k !== CACHE).map((k) => caches.delete(k)))
    )
  );
});

self.addEventListener("fetch", (event) => {
  const { request } = event;

  if (request.mode === "navigate") {
    // Navigasi: network dulu, gagal (offline) -> offline.html dari cache.
    event.respondWith(
      fetch(request).catch(() => caches.match("./offline.html"))
    );
    return;
  }

  // Non-navigasi (gambar, CSS, API, ...): cache-first untuk app shell,
  // selain itu network. JANGAN pernah membalas HTML offline untuk
  // request non-navigasi — itu merusak parsing gambar/JSON di klien.
  event.respondWith(
    caches.match(request).then((cached) => cached || fetch(request))
  );
});
