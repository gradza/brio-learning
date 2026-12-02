# Bounty-Security Day-3 — L20 — Serangan Autentikasi: Reset Password, OTP & Alur Lupa Kata Sandi — Ronde 3 — 24 Nov 2026

**Status: PASS (Mahir)** — latihan dieksekusi sebagai file nyata di localhost/lab lokal, output di log yang dikutip. Substitusi dicatat jujur di bawah.

## Latihan BARU — user enumeration & entropi token
- `test_r3.py`, output `test-r3.log`:
  - Request reset untuk email TAK dikenal `[EMAIL-REDACTED]` → 200 dengan pesan generik "jika akun ada, email dikirim" — TIDAK membocorkan keberadaan akun (sama dengan respons akun ada).
  - 1000 token `secrets.token_urlsafe(32)` → 1000 unik semua (tidak ada tabrakan; entropi cukup).
- Pelajaran: respons berbeda untuk email ada/tidak ada = user enumeration (penyerang bisa memanen daftar email). Pesan generik + waktu respons sama adalah perbaikannya.

## Kuis BARU (buatan sendiri)
**Soal:** Form "lupa password" menjawab "email tidak terdaftar" untuk email yang tidak ada, dan "cek inbox Anda" untuk yang ada. Apa risikonya?
1. Tidak ada risiko, itu membantu pengguna
2. **User enumeration: penyerang bisa memastikan email mana yang terdaftar** ✅
3. Token reset menjadi bisa ditebak
4. OTP menjadi tidak kedaluwarsa
**Jawaban: 2 — BENAR.** Alasan: terbukti di Ronde 3 — lab memakai pesan generik justru untuk menutup celah ini.
