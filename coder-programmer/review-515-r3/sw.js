// Service worker Daftar Belanja — update app-v1 -> app-v2.
// Basis: review-515-r2 (belanja-v2), diganti nama cache app-v1/app-v2 dan
// skipWaiting kini langsung saat install (bukan menunggu pesan halaman).
const CACHE_NAME = 'app-v2';
const PRECACHE = ['/', '/index.html', '/offline.html', '/manifest.webmanifest'];

self.addEventListener('install', (event) => {
  event.waitUntil(
    caches.open(CACHE_NAME).then((cache) => cache.addAll(PRECACHE))
  );
  // Ambil alih segera: SW baru tidak menunggu tab lama ditutup.
  self.skipWaiting();
});

self.addEventListener('activate', (event) => {
  event.waitUntil(
    caches.keys()
      .then((names) => Promise.all(
        names.filter((name) => name !== CACHE_NAME).map((name) => caches.delete(name))
      ))
      .then(() => self.clients.claim())
  );
});

self.addEventListener('fetch', (event) => {
  // Network-first untuk navigasi & data; fallback cache, lalu offline.html.
  event.respondWith(
    fetch(event.request)
      .then((response) => {
        const copy = response.clone();
        caches.open(CACHE_NAME).then((cache) => cache.put(event.request, copy));
        return response;
      })
      .catch(async () => {
        const cached = await caches.match(event.request);
        if (cached) return cached;
        if (event.request.mode === 'navigate') return caches.match('/offline.html');
        throw new Error('offline dan tidak ada di cache');
      })
  );
});
