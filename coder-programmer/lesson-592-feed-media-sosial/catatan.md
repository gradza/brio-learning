# 592 — System Design Feed Media Sosial: Push, Pull, dan Akun Selebritas
Track: System Design & Karier | 26 Des 2026

## Konsep (kata sendiri)
Feed menggabungkan unggahan banyak akun yang diikuti, diurutkan waktu/relevansi. Fan-out on write mendorong unggahan ke kotak feed semua pengikut saat dibuat (baca cepat, tulis mahal). Fan-out on read mengumpulkan saat aplikasi dibuka (tulis murah, baca berat). Akun selebritas mematahkan push: 1 unggahan x 1 juta pengikut = 1 juta penulisan. Sistem nyata hibrida: akun biasa di-push, selebritas di-pull saat baca lalu digabung dan diurutkan.

## Latihan & uji
main.py model 10 ribu+ pengguna: akun 100 pengikut -> 100 penulisan fan-out; akun seleb (100 ribu pengikut dalam model, hitungan 1 juta di catatan) -> 0 penulisan; feed pembaca menggabungkan push+pull terurut terbaru. Assert lulus. Rancangan 10 ribu pengguna: layanan unggahan, graf ikuti, kotak feed (cache), penggabung+pengurut, ambang seleb ~1.000 pengikut.

## Kuis
Q: Masalah utama fan-out on write untuk akun jutaan pengikut?
A: Satu unggahan memicu jutaan penulisan ke feed pengikut. Alasan: biaya tulis meledak sebanding jumlah pengikut, padahal banyak yang mungkin tidak membuka aplikasi.

## Refleksi
Hibrida adalah pola umum system design: dua strategi yang masing-masing gagal di ujung berbeda, digabung dengan ambang.

## Catatan jujur
Model in-memory Python stdlib; seleb dimodelkan 100 ribu pengikut demi kecepatan uji, angka 1 juta adalah hitungan kasar tertulis. Lokal, tanpa commit GitHub.
