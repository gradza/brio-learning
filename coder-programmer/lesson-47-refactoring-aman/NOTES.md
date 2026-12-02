# L47 — Refactoring yang Aman dengan Test (System Design & Karier)
# Ringkasan materi: refactoring = ubah struktur internal TANPA mengubah perilaku luar.
# Test adalah jaring pengaman: tulis dulu, refactor langkah kecil satu perubahan dalam
# satu waktu, jalankan test setiap langkah. Jangan campur refactoring dengan fitur baru.
# Code smell: fungsi melakukan 3+ hal, nama tidak jelas, duplikasi.
# Latihan (r1_refactor.py + r1_test.py): fungsi panjang hitung_total_belanja()
# (subtotal + diskon member + pajak + ongkir) -> dipecah jadi subtotal, diskon_member,
# tambah_pajak, ongkir + hitung_total_belanja_baru. 2 test perilaku ditulis dulu
# (member dekat = 209.800; bukan member jauh = 75.500), hijau sebelum dan sesudah
# refactor; 6 kasus perbandingan lama vs baru identik.
# Kuis Space: aturan utama refactoring = menjaga perilaku luar tetap sama sambil
# merapikan struktur (jawaban benar).
