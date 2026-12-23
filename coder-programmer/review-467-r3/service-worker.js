// 467 r3: precache app shell+offline; activate hapus lama; per-jenis request.
const CACHE = "app-shell-v3";
self.addEventListener("install", (e) => {
  e.waitUntil(caches.open(CACHE).then((c) =>
    c.addAll(["/", "/styles.css", "/app.js", "/offline.html"])));
});
self.addEventListener("activate", (e) => {
  e.waitUntil(caches.keys().then((keys) =>
    Promise.all(keys.filter((k) => k !== CACHE).map((k) => caches.delete(k)))));
});
self.addEventListener("fetch", (e) => {
  const url = new URL(e.request.url);
  if (url.pathname.startsWith("/api/")) {
    e.respondWith(fetch(e.request).catch(() => new Response(
      JSON.stringify({ error: "offline" }),
      { status: 503, headers: { "Content-Type": "application/json" } })));
  } else if (e.request.mode === "navigate") {
    e.respondWith(fetch(e.request).catch(() =>
      caches.match(e.request).then((r) => r || caches.match("/offline.html"))));
  } else if (url.origin === self.location.origin) {
    e.respondWith(caches.match(e.request).then((r) => r || fetch(e.request)));
  }
});
