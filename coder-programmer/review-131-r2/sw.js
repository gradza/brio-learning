const CACHE = 'katalog-v1';
const ASET = ['/', '/index.html', '/style.css', '/app.js'];
self.addEventListener('install', e => e.waitUntil(
  caches.open(CACHE).then(c => c.addAll(ASET))));
self.addEventListener('activate', e => e.waitUntil(
  caches.keys().then(nama => Promise.all(
    nama.filter(n => n !== CACHE).map(n => caches.delete(n))))));
self.addEventListener('fetch', e => {
  const url = new URL(e.request.url);
  if (url.pathname.endsWith('data.json')) {
    // Network First: data terbaru dulu, fallback cache saat offline
    e.respondWith(fetch(e.request).then(res => {
      const salin = res.clone();
      caches.open(CACHE).then(c => c.put(e.request, salin));
      return res;
    }).catch(() => caches.match(e.request)));
  } else {
    // Cache First: aset statis
    e.respondWith(caches.match(e.request).then(
      hit => hit || fetch(e.request)));
  }
});
