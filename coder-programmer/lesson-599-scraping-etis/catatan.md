# Lesson 599 — Web Scraping yang Etis dan Legal dengan Python

Track: Python & Data. Latihan asli: buka robots.txt situs publik, catat
yang dilarang, ambil judul + tautan satu halaman yang diizinkan dengan
jeda 1 detik, tulis 3 baris catatan etika.

## Substitusi jujur

Tidak ada situs nyata yang di-scrape. Dipakai halaman contoh lokal +
robots.txt contoh di dalam `main.py` (stdlib-only, `html.parser`), dengan
alur etika yang sama: robots dibaca dulu, path terlarang (`/admin/`,
`/pribadi/`) dilewati, tautan domain lain dilewati, jeda 1 detik
antar-request disimulasikan (dicatat, tidak benar-benar tidur).

Hasil run: judul "Beranda Contoh — Berita Hari Ini" dan 5 tautan
terekstrak; yang akan diambil hanya /artikel/1, /artikel/2, /tentang;
`/admin/rahasia` dilewati karena dilarang robots.txt. Assert nyata
memeriksa judul, daftar ambil persis, tidak ada path terlarang, dan jeda
tercatat [1.0, 1.0, 1.0]. `python3 main.py` → PASS.

## Tiga baris catatan etika yang dipatuhi

1. Periksa robots.txt dan syarat layanan (ToS) sebelum mengambil apa pun;
   path yang dilarang tidak disentuh.
2. Utamakan API resmi bila tersedia — scraping hanya bila tidak ada jalur
   resmi dan tidak melanggar ToS.
3. Beri jeda antar-request (≥1 detik), batasi volume, dan identifikasi diri
   dengan User-Agent jujur agar tidak membebani server orang lain.

## Kuis

"Langkah pertama sebelum melakukan scraping sebuah situs adalah..."
Pilihan: 0 banyak request sekaligus, 1 memeriksa robots.txt, syarat
layanan, dan ketersediaan API resmi, 2 mengganti User-Agent agar seperti
browser, 3 mengunduh seluruh situs.

**Jawaban: indeks 1 — memeriksa robots.txt, syarat layanan, dan
ketersediaan API resmi.** Izin dan jalur resmi menentukan apakah
scraping boleh dilakukan sama sekali, sebelum soal teknis apa pun.
