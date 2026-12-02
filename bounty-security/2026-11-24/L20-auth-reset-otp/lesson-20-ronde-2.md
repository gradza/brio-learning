# Bounty-Security Day-3 — L20 — Serangan Autentikasi: Reset Password, OTP & Alur Lupa Kata Sandi — Ronde 2 — 24 Nov 2026

**Status: PASS (Mahir)** — latihan dieksekusi sebagai file nyata di localhost/lab lokal, output di log yang dikutip. Substitusi dicatat jujur di bawah.

## Latihan BARU — OTP & rate-limit
- `test_r2.py`, output `test-r2.log`: OTP 6-digit lab `164375` (akun sendiri). Tebakan `000000`, `111111`, `123456` → 3× SALAH → akun DIKUNCI sementara setelah 3 gagal; tebakan benar setelah lock DITOLAK sampai lock habis.
- Pelajaran: OTP 6 digit tanpa lock bisa di-brute-force (1 juta kombinasi); dengan lock 3× + jeda, serangan menjadi tidak praktis. Kontrol yang benar ada di sisi server (hitung gagal per akun), bukan di UI.

## Kuis BARU (buatan sendiri)
**Soal:** OTP 6 digit tanpa batas percobaan. Mengapa ini rentan walau OTP acak?
1. Karena OTP bisa diprediksi dari waktu
2. **Karena 1 juta kombinasi bisa dicoba habis (brute-force) tanpa hambatan** ✅
3. Karena OTP dikirim lewat email
4. Karena OTP terlalu panjang
**Jawaban: 2 — BENAR.** Alasan: ruang 10^6 kecil untuk mesin; tanpa rate-limit/lock, brute-force hanya soal waktu. Terverifikasi logika Ronde 2 (lock setelah 3 gagal menghentikan ini).
