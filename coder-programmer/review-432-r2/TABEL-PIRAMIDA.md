# Bedah piramida terbalik (90 e2e / 15 integrasi / 20 unit, 50 menit, flaky)
| Skenario | Level terendah | Nyata | Fake/mock | Risiko ditangkap |
|---|---|---|---|---|
| a. Validasi kata sandi >=8 + angka | Unit | fungsi validasi | tidak ada | aturan batas salah |
| b. Filter katalog level/kategori/harga | Unit (+1 integrasi query) | logika filter | data katalog contoh | kombinasi filter salah |
| c. Bayar sukses membuka akses + simpan transaksi | Integrasi | DB uji + handler pembayaran | gateway (fake/sandbox) | akses tidak terbuka / transaksi tak tercatat |
| d. Email kuitansi via layanan eksternal | Integrasi | pemicu + template | layanan email (fake) | email tak terkirim/format salah |
| e. Checkout sampai halaman sukses | E2E | browser + app + DB uji | gateway sandbox | alur kritis putus di UI |
| f. Sesi kedaluwarsa di checkout -> login, keranjang utuh | E2E (1) + unit guard sesi | browser + sesi | - | keranjang hilang / redirect salah |

E2E yang dipertahankan (maks 3): e (checkout sukses = pendapatan),
f (kedaluwarsa sesi saat checkout), dan login->beli->akses kursus.
Kritis karena langsung menyentuh uang/akses pengguna dan hanya terlihat
di perjalanan utuh; sisanya cukup di level lebih rendah.

Unit test nyata: main.js (validasi kata sandi, termasuk batas 7 vs 8).
Lebih cepat (milis, tanpa browser/DB/jaringan) dan kegagalan menunjuk
langsung fungsi+kasus, bukan langkah UI mana yang flaky.

3 langkah migrasi pertama:
1. Turunkan e2e logika murni (a, b, variasi validasi/filter) jadi unit test;
   hapus e2e duplikatnya. Dampak: suite jauh lebih cepat.
2. Ganti e2e pembayaran/email berulang jadi integrasi dengan fake/sandbox
   gateway+email (c, d), termasuk contract test format respons gateway.
3. Sisakan <=3 e2e alur kritis, jalankan terpisah (nightly/pre-release)
   dengan retry+trace agar flaky tidak memblokir tiap PR.
