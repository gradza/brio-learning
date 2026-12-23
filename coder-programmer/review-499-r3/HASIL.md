# 499 — Bukti harness simulasi SW

Precache: ['/', '/app.js', '/index.html', '/offline.html', '/styles.css']
S1 reload utama offline -> cache beranda: True
S2 /tentang.html belum dikunjungi, offline -> offline.html + tombol coba lagi: True
S3 online lagi /tentang.html -> halaman asli (tak terjebak): True
POST /api/kupon status 200, GET /api/data status 200, ada API di cache: False
Statis 404 /hilang.css status 404, masuk cache: False
Kunci cache akhir: ['/', '/app.js', '/index.html', '/offline.html', '/styles.css', '/tentang.html']

Jujur: ini harness vm Node dengan mock caches/fetch yang menjalankan service-worker.js asli, BUKAN DevTools/browser — siklus hidup SW, update versi, dan perilaku cache browser asli belum dibuktikan.
