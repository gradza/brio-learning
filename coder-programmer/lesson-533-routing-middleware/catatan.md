# 533 — Routing dan middleware (Backend & API, Dasar, set)

## Konsep inti (kata sendiri)
Routing memetakan method+path ke handler; segmen {id} menangkap parameter path. Middleware membungkus handler: jalan sebelum/sesudah (logging) atau bisa memutus rantai lebih awal (auth 401 tanpa memanggil handler). Urutan middleware penting: auth sebelum handler, logging mengelilingi semuanya. 404 saat tak ada rute cocok, termasuk path cocok tapi method beda.

## Latihan
Berkas: main.py. Latihan dikerjakan lokal di folder ini saja — TANPA commit/push GitHub (instruksi run ini), jadi bagian "commit ke GitHub" pada teks latihan Space tidak dilakukan dan tidak diklaim dilakukan.

## Refleksi
- Berhasil: Router regex + dua middleware lulus assert: param tertangkap, log urut masuk-keluar, 404 dan 401 benar.
- Gagal / batas jujur: Token diteruskan lewat kwarg demi kesederhanaan, bukan header HTTP sungguhan; server HTTP nyata tidak dijalankan.
- Coba besok: Pasang ke http.server stdlib dan baca header Authorization sungguhan.

## Kuis
Pertanyaan Space: langkah paling efektif menguasai topik "Routing dan middleware"?
Jawaban saya: opsi indeks 1 — "Menulis ulang contoh dengan tangan, mengubahnya, dan menjelaskan ulang dengan kata sendiri".
Alasan: persis pola 3 langkah di materi Space dan yang dilakukan latihan ini (tulis dari nol, ubah variabel/uji batas, jelaskan di catatan ini); membaca/menghafal/menonton tanpa praktik tidak membangun kemampuan memakai topiknya.
