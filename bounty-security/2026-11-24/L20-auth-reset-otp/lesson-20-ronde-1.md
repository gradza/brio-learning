# Bounty-Security Day-3 — L20 — Serangan Autentikasi: Reset Password, OTP & Alur Lupa Kata Sandi — Ronde 1 — 24 Nov 2026

**Status: PASS (Mahir)** — latihan dieksekusi sebagai file nyata di localhost/lab lokal, output di log yang dikutip. Substitusi dicatat jujur di bawah.

## Materi (Space)
- Reset password aman: token acak kriptografis, sekali pakai, terikat ke pengguna, kedaluwarsa singkat, tidak membocorkan keberadaan akun, tidak bisa ditebak/di-reuse.
- Serangan umum: token bisa ditebak (sequential/timestamp), token tidak expire, token bisa dipakai ulang, token tidak terikat email (ganti parameter email → reset akun orang lain), OTP tanpa rate-limit (brute-force 6 digit = 1 juta kombinasi).

## Latihan Space (30 mnt) — lab lokal `app.py` (127.0.0.1:8892), 2 akun lab milik sendiri
- `test_r1.py`, output `test-r1.log`:
  - Token alice vs bob: panjang 43 karakter, BERBEDA (`secrets.token_urlsafe(32)`).
  - Token alice dipakai 1× → 200 reset berhasil; dipakai ULANG → 400 "token sudah dipakai".
  - Token bob + parameter email alice → 400 "token tidak cocok dengan email" (tamper GAGAL — token terikat email).
  - Token bob + email bob → 200. Token acak → 400 "token tidak valid".

## Kuis Space (Ronde 1)
**Soal:** Praktik reset password paling aman?
**Jawaban benar:** "Token acak kriptografis, sekali pakai, terikat ke pengguna, dan kedaluwarsa dalam waktu singkat." ✅
**Alasan:** keempat sifat itu persis yang diuji di lab (acak 43 char, sekali pakai, terikat email, exp 900 dtk).

## Substitusi (jujur)
- **Lab PortSwigger TIDAK dipakai** (butuh browser) → aplikasi reset-password lokal buatan sendiri (stdlib, 2 akun lab). Tidak ada pengujian akun orang lain / sistem nyata.
