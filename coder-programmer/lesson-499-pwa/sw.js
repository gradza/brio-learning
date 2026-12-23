// 499: service worker cache app shell berversi.
const CACHE = "app-shell-v2";               // naikkan versi tiap rilis
const ASET = ["/", "/index.html", "/app.js"];
self.addEventListener("install", (e) => {
  e.waitUntil(caches.open(CACHE).then((c) => c.addAll(ASET)));
});
self.addEventListener("activate", (e) => {
  e.waitUntil(caches.keys().then((kunci) => Promise.all(
    kunci.filter((k) => k !== CACHE).map((k) => caches.delete(k)))));
});
self.addEventListener("fetch", (e) => {
  e.respondWith(caches.match(e.request).then((hit) => hit || fetch(e.request)));
});
