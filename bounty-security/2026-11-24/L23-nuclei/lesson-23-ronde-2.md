# Bounty-Security Day-3 — L23 — Nuclei: Template Scanning, Menulis Template Sendiri & Batas Etis Pemindaian Massal — Ronde 2 — 24 Nov 2026

**Status: PASS (Mahir)** — latihan dieksekusi sebagai file nyata di localhost/lab lokal, output di log yang dikutip. Substitusi dicatat jujur di bawah.

## Latihan BARU — template YAML sendiri
- `exposed-header.yaml`: template buatan sendiri (id `lab-exposed-header`, severity medium, matcher kata `LabShop` / `PK fake backup` pada `/` dan `/backup.zip`).
- `nuclei_sim_r2.py`, output `nuclei-run2.log`: template kustom 2/2 MATCH (`/` → header LabShop True; `/backup.zip` → PK True); template robots (Disallow /admin) MATCH; **FP check: template backup di `/` → False (PASS)** — matcher tidak memberi false positive di path yang salah.
- Pelajaran: template yang baik spesifik (matcher + path), bukan sekadar "status 200". Template generik = banjir FP.

## Kuis BARU (buatan sendiri)
**Soal:** Template Nuclei buatanmu match di 100 dari 1000 host yang di-scan. Langkah pertama yang benar?
1. Laporkan semuanya sebagai temuan
2. **Verifikasi manual segelintir match: cek apakah itu false positive (mis. halaman error kustom) sebelum melapor** ✅
3. Naikkan thread agar scan lebih cepat
4. Turunkan severity agar terlihat penting
**Jawaban: 2 — BENAR.** Alasan: match template ≠ kerentanan (FP check Ronde 2 membuktikan matcher bisa salah sasaran); triase manual atas sampel adalah bagian dari pekerjaan.
