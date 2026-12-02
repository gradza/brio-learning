# Bounty-Security Day-3 — L21 — Mass Assignment & Excessive Data Exposure — Ronde 2 — 24 Nov 2026

**Status: PASS (Mahir)** — latihan dieksekusi sebagai file nyata di localhost/lab lokal, output di log yang dikutip. Substitusi dicatat jujur di bawah.

## Latihan BARU — endpoint fixed (DTO allowlist)
- `test_r2.py`, output `test-r2.log`: reset ke `role:user` dulu, lalu `PATCH /api/profile-fixed {name: Alice2, role: admin, isAdmin: True}` → respons `role: user, isAdmin: False` (field sensitif DITOLAK), `name: Alice2` (field sah BERUBAH).
- Pelajaran: allowlist bekerja di sisi server — klien tetap bisa MENGIRIM field jahat, tapi server mengabaikannya. Validasi di UI saja tidak cukup (penyerang memakai curl/intercept).

## Kuis BARU (buatan sendiri)
**Soal:** Form profil di UI tidak menampilkan field `role`, tapi API tetap menerimanya. Mengapa ini tetap rentan?
1. Karena UI bisa diubah pengguna
2. **Karena penyerang tidak memakai UI — ia mengirim request langsung ke API** ✅
3. Karena field role tersimpan di cookie
4. Karena tidak ada enkripsi
**Jawaban: 2 — BENAR.** Alasan: terbukti Ronde 1 — PATCH via script langsung mengubah role tanpa menyentuh UI; UI bukan pengamanan.
