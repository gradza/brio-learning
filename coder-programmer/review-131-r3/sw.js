const CACHE = 'katalog-v1';
self.addEventListener('activate', e => e.waitUntil(
  caches.keys().then(ns => Promise.all(ns.filter(n => n !== CACHE).map(n => caches.delete(n))))));
self.addEventListener('fetch', e => {
  const url = new URL(e.request.url);
  const simpan = res => { const c = res.clone(); caches.open(CACHE).then(k => k.put(e.request, c)); return res; };
  if (e.request.mode === 'navigate' || url.pathname.endsWith('data.json')) {
    // Network First
    e.respondWith(fetch(e.request).then(simpan).catch(() => caches.match(e.request)));
  } else if (/\.(css|js)$/.test(url.pathname)) {
    // Cache First
    e.respondWith(caches.match(e.request).then(h => h || fetch(e.request).then(simpan)));
  } else if (/\.(png|jpg|webp)$/.test(url.pathname)) {
    // Stale-While-Revalidate
    e.respondWith(caches.match(e.request).then(h => {
      const jaringan = fetch(e.request).then(simpan).catch(() => h);
      return h || jaringan;
    }));
  }
});
