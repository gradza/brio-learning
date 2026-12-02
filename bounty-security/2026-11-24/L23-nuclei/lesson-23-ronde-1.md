# Bounty-Security Day-3 — L23 — Nuclei: Template Scanning, Menulis Template Sendiri & Batas Etis Pemindaian Massal — Ronde 1 — 24 Nov 2026

**Status: PASS (Mahir)** — latihan dieksekusi sebagai file nyata di localhost/lab lokal, output di log yang dikutip. Substitusi dicatat jujur di bawah.

## Materi (Space)
- Nuclei = scanner berbasis template YAML (id, info/severity, requests, matchers). Pakai template kecil, severity medium ke atas, rate limit, thread rendah, HANYA target in-scope yang mengizinkan.
- Batas etis: jangan scan massal situs nyata; template tidak merusak (tanpa payload destruktif); hormati rate program.

## Latihan Space (30 mnt) — simulasi Nuclei vs lab lokal 127.0.0.1:8891
- `nuclei_sim.py`, output `nuclei-run1.log` (final, setelah perbaikan header):
  - `tech-detect [info]` → MATCH (Server LabShop/1.0) — info, terfilter dari HIT karena severity < medium.
  - `http-missing-security-headers [medium]` → MATCH (tanpa CSP).
  - `exposed-backup-file [high]` → MATCH (`/backup.zip` berawalan PK).
  - `exposed-git-config [medium]` → MATCH (`/.git/config` berawalan `[core]`).
  - `exposed-panel [low]` → MATCH tapi TERFILTER (severity low < medium).
  - HITS severity≥medium: 3. Rate 10 req/detik (sleep 0,1).

## Kuis Space (Ronde 1)
**Soal:** Batas etis terpenting saat memakai Nuclei?
**Jawaban benar:** "Hanya memindai target in-scope yang mengizinkan, dengan rate terkendali dan template yang tidak merusak." ✅
**Alasan:** persis yang dijalankan — localhost lab sendiri, rate 10/detik, template baca-saja.

## Substitusi & koreksi (jujur)
- **Nuclei TIDAK terinstal** (`which nuclei` kosong) → disimulasikan Python (template sebagai daftar check + matcher). Bukan Nuclei asli; logika template/matcher/severity-filter direproduksi.
- **Juice Shop TIDAK dipakai** (Docker tidak ada) → lab lokal `app_lab.py` (salinan lab L18).
- **Koreksi:** run pertama tech-detect & backup-template FALSE NEGATIVE karena header `Server` ganda (default BaseHTTP menutupi LabShop) — lihat koreksi L18. Setelah perbaikan `server_version`, rerun: tech-detect MATCH, backup MATCH, semua PASS. Run pertama yang gagal dicatat, tidak disembunyikan.
