# Catatan 515 — PWA offline

## Strategi

- **App shell** (`index.html`, `styles.css`, `app.js`, `manifest.webmanifest`,
  `offline.html`): di-precache saat `install`, dilayani **cache-first**.
  Aplikasi tetap terbuka tanpa jaringan.
- **API** (`/api/*`): **network-first** — coba jaringan agar data segar,
  simpan salinannya ke cache `api-v1`; saat offline jawab dari cache terakhir
  dengan header `X-From-Cache: 1` (UI menandai data mungkin basi); bila belum
  pernah ada cache, balas JSON `503` yang jujur, bukan data karangan.
- Navigasi ke halaman yang tidak ada di cache saat offline → `offline.html`.

## Aset yang tampil offline (terbukti di harness)

`index.html`, `styles.css` (dan seluruh app shell), `offline.html` sebagai
fallback navigasi, serta respons `/api/notes` terakhir dari cache.

## Kejujuran pengujian

Uji di sini memakai harness Node (`harness.js`) dengan mock Cache Storage dan
fetch online/offline — yang terbukti adalah **logika handler** service worker.
Tidak ada uji DevTools/browser: registrasi SW, kriteria installability
(termasuk berkas ikon 192/512 yang di manifest hanya dirujuk, belum dibuat
sebagai PNG nyata), dan perilaku cache HTTP browser belum dibuktikan.
