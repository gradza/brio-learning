# L48 Review 2 — Memperbaiki piramida pengujian yang terbalik (Kalkulator Ongkir).
# Masalah awal: 15 E2E (12 menit) vs 2 integration vs 3 unit — piramida terbalik.
# Dua masalah utama: (1) E2E lambat & rapuh — tiap perubahan kecil menjalankan
# 15 alur penuh lewat UI/server, umpan balik lambat; (2) logika tarif yang murah
# diuji di level termahal — bug tarif (mis. batas berat) baru ketahuan setelah
# 12 menit, padahal bisa ketahuan dalam milidetik di unit test.
# Yang dibuat: 5 unit test hitungOngkir (0 kg, batas 20 kg, jarak 100 km,
# ekspres vs reguler, layanan tidak dikenal) + 2 integration test POST /ongkir
# (tarif dari DB, layanan tidak tersedia -> 400) + 1 skenario E2E happy path
# (curl, ongkir Rp28.500 untuk 3 kg / 25 km / reguler).
# Yang dipindahkan: semua pengecekan tarif (batas berat/jarak, pengali layanan,
# layanan tidak dikenal) TURUN dari E2E ke unit test; pengecekan tarif-dari-DB
# dan error layanan TURUN dari E2E ke integration test. E2E tinggal 1 skenario
# happy path. Perkiraan waktu: 15 E2E (~12 menit) -> 5 unit (~1 detik) + 2
# integration (~2 detik) + 1 E2E (~1 menit) = hemat ~11 menit per jalan CI.
# Kuis Review 2: diskon berubah tapi checkout tidak berubah padahal unit test
# diskon lolos -> tambahkan integration test backend <-> API checkout, karena
# masalahnya ada di interaksi antar komponen (jawaban benar).

# L48 Review 3 — Piramida pengujian pendaftaran akun baru.
# Tabel keputusan 5 kasus: (a) email tidak valid -> unit; (b) password < 8 ->
# unit; (c) email sudah terdaftar -> integration; (d) DB gagal simpan ->
# integration; (e) email konfirmasi tidak terkirim -> integration. 2 unit test
# (email + password, edge: tepat 8 karakter lolos); 1 integration test (4
# skenario: tersimpan, duplikat ditolak, DB gagal dilaporkan, email gagal
# dilaporkan + pengguna tetap tersimpan); 1 E2E happy path (curl POST /daftar ->
# 200 'Pendaftaran berhasil, cek email konfirmasi', pengguna tersimpan di
# r3_pengguna.json). Refleksi: semua kasus gagal SENGAJA tidak di-E2E-kan —
# sudah tertutup unit+integration yang cepat dan mudah dilacak.
# Kuis Review 3: ratusan E2E lambat/rapuh + unit sedikit -> pindahkan sebagian
# besar pengujian ke unit + integration yang cepat dan stabil, E2E hanya untuk
# alur kritis (jawaban benar).
