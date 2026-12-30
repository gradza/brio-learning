# Catatan 601 — Publikasi ke Play Store dan App Store

Checklist satu halaman ada di `checklist.md`; `main.py` memvalidasi kelengkapannya
(semua 6 seksi wajib, tahapan rollout 5→20→50→100%, ambang halt berangka).

Poin kunci:
- Package name/bundle ID permanen; kunci signing yang hilang tanpa cadangan bisa
  mengunci kita dari memperbarui aplikasi sendiri — karena itu cadangan di 2 lokasi.
- Deklarasi data (Data Safety / Privacy Label) harus cocok dengan perilaku asli
  aplikasi; ketidaksesuaian adalah penyebab penolakan review yang umum.
- Rilis bertahap membatasi radius ledakan: masalah serius terlihat di 5% pengguna
  dan rollout bisa di-halt sebelum menjangkau semua orang.

Substitusi jujur: tidak ada akun Play Console/App Store Connect yang dibuka dan
tidak ada unggahan sungguhan; ini checklist + validator lokal saja.

## Kuis
"Mengapa rilis bertahap ke sebagian kecil pengguna lebih aman?"
Jawaban: idx1 — "Masalah serius dapat dihentikan sebelum menjangkau semua pengguna".
Alasan: crash/ANR/keluhan terlihat pada kohort kecil; rollout di-halt, perbaikan
dirilis, mayoritas pengguna tidak pernah terkena versi bermasalah. Bukan soal
peringkat toko, bukan pengganti pengujian internal, dan tidak mengubah ukuran aplikasi.
