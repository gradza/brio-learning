// SW fallback offline. Precache app shell INTI saja (bukan semua route/API).
const CACHE = "shell-v1";
const APP_SHELL = ["/", "/index.html", "/offline.html", "/styles.css", "/app.js"];
const STATIC_EXT = /\.(?:css|js|png|jpg|svg|woff2)$/;

self.addEventListener("install", (event) => {
  event.waitUntil(caches.open(CACHE).then((c) => c.addAll(APP_SHELL)));
});

self.addEventListener("activate", (event) => {
  event.waitUntil(
    caches.keys().then((keys) =>
      Promise.all(keys.filter((k) => k !== CACHE).map((k) => caches.delete(k))))
  );
});

self.addEventListener("fetch", (event) => {
  const req = event.request;
  const url = new URL(req.url);
  // Non-GET: teruskan ke network, JANGAN pernah cache (POST kupon dll).
  if (req.method !== "GET") return;
  if (req.mode === "navigate") {
    // Navigasi: network-first, simpan respons ok, fallback cache lalu offline.
    event.respondWith(
      fetch(req)
        .then((res) => {
          if (res.ok) {
            const salinan = res.clone();
            event.waitUntil(caches.open(CACHE).then((c) => c.put(req, salinan)));
          }
          return res;
        })
        .catch(async () => (await caches.match(req)) || caches.match("/offline.html"))
    );
    return;
  }
  // Aset statis GET same-origin: cache-first.
  if (url.origin === self.location.origin && STATIC_EXT.test(url.pathname)) {
    event.respondWith(
      caches.match(req).then((cached) =>
        cached ||
        fetch(req).then((res) => {
          if (res.ok) {  // non-ok (404/500) jangan cache
            const salinan = res.clone();
            event.waitUntil(caches.open(CACHE).then((c) => c.put(req, salinan)));
          }
          return res;
        })
      )
    );
    return;
  }
  // Sisanya (GET API dll): network saja, tidak di-cache.
});
