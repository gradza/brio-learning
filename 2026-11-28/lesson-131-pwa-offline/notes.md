# L131 — PWA dan Strategi Offline

File: index.html + manifest.json + sw.js (cache index.html, offline.html,
manifest.json) + offline.html. `node --check sw.js` lolos (sintaks valid).

Catatan jujur: pendaftaran service worker + uji matikan jaringan via
DevTools tidak bisa dilakukan di mesin ini (tidak ada browser GUI).
Yang terverifikasi: manifest valid JSON, sw.js sintaks valid, strategi
cache-first dengan fallback offline.html tertulis di kode.

Perilaku yang diharapkan saat diuji di browser: refresh dengan jaringan
mati tetap menampilkan index.html dari cache; request lain yang tidak
di-cache menampilkan offline.html.

## Kuis
Q: Apa fungsi utama service worker dalam PWA?
A: Mencegat permintaan jaringan dan mengatur cache agar aplikasi bisa
   offline. (opsi 1 — benar)
