# Bounty-Security Day-3 — L21 — Mass Assignment & Excessive Data Exposure — Ronde 3 — 24 Nov 2026

**Status: PASS (Mahir)** — latihan dieksekusi sebagai file nyata di localhost/lab lokal, output di log yang dikutip. Substitusi dicatat jujur di bawah.

## Latihan BARU — nested & alias field
- `test_r3.py`, output `test-r3.log`: `PATCH /api/profile-fixed {"profile":{"role":"admin"}, "verified":True, "email":"[EMAIL-REDACTED]"}` → `role` tetap `user`, tidak ada field `verified` baru, `email` berubah ke `[EMAIL-REDACTED]`.
- Pelajaran: penyerang mencoba (a) nested object `profile.role`, (b) alias `verified` (mirip `isVerified`). Allowlist ketat (hanya `name`, `email` di level atas) menolak keduanya. DTO harus menolak field tak dikenal secara eksplisit, bukan hanya mengabaikan yang dikenal-berbahaya (denylist kalah melawan alias baru).

## Kuis BARU (buatan sendiri)
**Soal:** Mengapa allowlist lebih kuat daripada denylist (blokir `role`/`isAdmin` saja) untuk mass assignment?
1. Karena denylist lebih cepat
2. **Karena field berbahaya baru/alias (mis. `verified`, nested `profile.role`) lolos dari denylist yang hanya mengenal nama lama** ✅
3. Karena allowlist tidak butuh DTO
4. Karena denylist tidak bisa dipakai di JSON
**Jawaban: 2 — BENAR.** Alasan: terbukti Ronde 3 — alias & nested lolos dari logika "blokir nama yang dikenal", tapi tertahan allowlist.
