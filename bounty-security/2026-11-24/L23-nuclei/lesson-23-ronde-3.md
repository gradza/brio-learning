# Bounty-Security Day-3 — L23 — Nuclei: Template Scanning, Menulis Template Sendiri & Batas Etis Pemindaian Massal — Ronde 3 — 24 Nov 2026

**Status: PASS (Mahir)** — latihan dieksekusi sebagai file nyata di localhost/lab lokal, output di log yang dikutip. Substitusi dicatat jujur di bawah.

## Latihan BARU — template ketiga + bukti rate & etika
- `nuclei_sim_r3.py`, output `nuclei-run3.log`: template ketiga (deteksi `/config.php.bak`) + 5 path; found 5/5 (`/config.php.bak, /old.php, /.git/config, /api/users, /admin/login`); elapsed 0,54 dtk untuk 5 req (sleep 0,1/req — rate dihormati); assert target `127.0.0.1` (localhost-only) lolos.
- Etika: scan massal (mis. seluruh internet / daftar host acak) TIDAK dilakukan dan TIDAK akan dilakukan tanpa izin tertulis tiap target — Nuclei memudahkan scan massal, justru di situlah batas etis paling sering dilanggar.

## Kuis BARU (buatan sendiri)
**Soal:** Mana yang melanggar etika pemindaian massal dengan Nuclei?
1. Scan lab localhost sendiri dengan 5 template
2. Scan aset in-scope program dengan rate sesuai aturan
3. **Scan 10.000 host acak dari internet tanpa izin, memakai template intrusif** ✅ (jawaban: ini pelanggarnya)
4. Menulis template sendiri lalu mengujinya di localhost
**Jawaban: 3 — BENAR.** Alasan: tanpa izin + skala massal + template intrusif = tiga pelanggaran sekaligus (scope, rate, non-destruktif). Ronde 1–3 melakukan kebalikannya.
