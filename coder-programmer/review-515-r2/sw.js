// Service worker Daftar Belanja — cache belanja-v2 (menggantikan belanja-v1).
const CACHE_NAME = 'belanja-v2';
const PRECACHE = ['/', '/index.html', '/offline.html', '/manifest.webmanifest'];

self.addEventListener('install', (event) => {
  event.waitUntil(
    caches.open(CACHE_NAME).then((cache) => cache.addAll(PRECACHE))
  );
  // Sengaja TIDAK skipWaiting() otomatis: SW baru menunggu sampai tab lama
  // ditutup agar pengguna tidak berganti versi di tengah sesi. Aktifkan
  // skipWaiting hanya lewat pesan eksplisit dari halaman (tombol "Perbarui").
});

self.addEventListener('message', (event) => {
  if (event.data === 'SKIP_WAITING') self.skipWaiting();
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
