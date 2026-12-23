# Review 131 ronde 2 — PWA strategi cache
data.json network-first: online selalu terbaru, offline data terakhir. style.css cache-first: cepat, tetapi tanpa naikkan versi cache, CSS baru tak pernah diambil. Activate menghapus cache versi lama.
Pengujian DevTools (offline toggle, Cache Storage) tidak dijalankan di VM ini; perilaku diverifikasi lewat isi sw.js + simulasi.
Kuis: artikel terbaru saat online, terbaca saat putus = Network First dengan fallback cache.
