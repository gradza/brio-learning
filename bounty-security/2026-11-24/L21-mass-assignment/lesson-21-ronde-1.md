# Bounty-Security Day-3 — L21 — Mass Assignment & Excessive Data Exposure — Ronde 1 — 24 Nov 2026

**Status: PASS (Mahir)** — latihan dieksekusi sebagai file nyata di localhost/lab lokal, output di log yang dikutip. Substitusi dicatat jujur di bawah.

## Materi (Space)
- Mass assignment: server menerima SEMUA field JSON dari klien dan langsung mengikatnya ke objek (mis. `role`, `isAdmin`, `isVerified`) → penyerang menaikkan hak sendiri lewat update profil.
- Perbaikan: allowlist field via DTO khusus; abaikan field lain.
- Excessive data exposure: respons API berisi field sensitif (SSN, api_key, internal_notes) yang tidak ditampilkan UI — penyerang cukup membaca respons.

## Latihan Space (30 mnt) — lab lokal `app.py` (127.0.0.1:8893), akun lab sendiri
- `test_r1.py`, output `test-r1.log`:
  - Sebelum: `alice {role: user, isAdmin: False, isVerified: False}`.
  - `PATCH /api/profile {role: admin, isAdmin: True, isVerified: True}` → tersimpan; `GET` ulang membuktikan `isAdmin: True` permanen di state lab.
  - `GET /api/profile-full` → respons berisi `ssn: 000-00-0000 (FAKE)`, `internal_notes`, `api_key: lab-only-fake` — excessive data exposure TERBUKTI (semua nilai fiktif lab).

## Kuis Space (Ronde 1)
**Soal:** Pencegahan mass assignment paling kuat?
**Jawaban benar:** "Menggunakan allowlist field yang boleh ditulis melalui DTO khusus dan mengabaikan field lain." ✅
**Alasan:** persis perbaikan yang diuji di Ronde 2 (`/api/profile-fixed`).

## Substitusi (jujur)
- **Juice Shop / lab PortSwigger TIDAK dipakai** (Docker/browser tidak tersedia) → API profil lokal buatan sendiri. Tidak ada pengujian sistem nyata.
