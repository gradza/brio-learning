# Audit piramida terbalik pemesanan tiket (40 E2E / 5 integrasi / 10 unit)
| Perilaku | Level terendah cukup | Nyata | Mock/stub | Alasan risiko |
|---|---|---|---|---|
| Validasi tanggal sudah lewat | Unit | fungsi validasi | jam/hari ini disuntik | aturan batas murni |
| Kuota habis | Unit + integrasi | logika kuota; DB uji utk hitung kursi | - | race/kelebihan jual di DB |
| Harga akhir pekan | Unit | fungsi harga | tanggal contoh | perhitungan murni |
| Penyimpanan booking ke DB | Integrasi | DB uji + repository | - | skema/query salah |
| Email konfirmasi | Integrasi | pemicu + template | layanan email stub | format/pemicu, bukan UI |
| Pembayaran berhasil | Integrasi | handler + DB uji | gateway sandbox/fake | status+booking konsisten |
| Pembayaran ditolak | Integrasi | handler + DB uji | gateway fake (decline) | booking tidak terkonfirmasi |
| Halaman sukses tampil | E2E (1) | browser+app+DB uji seed | gateway+email stub | perjalanan pengguna utuh |

E2E dipertahankan maks 2: (1) pesan->bayar (stub)->halaman sukses,
(2) kuota habis saat checkout menampilkan pesan dan tidak membuat booking.
Stabil lewat seed data deterministik, stub email/pembayaran, tunggu kondisi
(bukan sleep), dan isolasi data per test.

Test turun level: main.js (AAA harga akhir pekan + validasi tanggal,
kasus batas hari ini/kemarin).

Estimasi CI (main.js): sebelum ~83 menit, sesudah ~12,3 menit.
Trade-off: variasi UI murni tidak lagi terlihat di tiap kombinasi; risiko
itu ditutup 2 E2E kritis + integrasi contract, dan kegagalan jadi jauh
lebih cepat serta mudah didiagnosis. Cakupan yang mungkin hilang: bug
peramban/layout spesifik yang hanya muncul di jalur non-kritis.
