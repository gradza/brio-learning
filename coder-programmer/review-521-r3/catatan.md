# Review 521 r3 — CI/CD Mobile failure drill (reviewId 409)

Latihan berkas nyata: `main.py` (stdlib, `python3 -S main.py` PASS, assert di dalam).

## Kuis

Soal: lockfile berubah tetapi cache hit terus memakai paket lama — penyebab/perbaikan?

**Jawaban benar: opsi indeks 2** — Kunci cache bersifat statis sehingga tidak berubah saat lockfile berubah; sertakan hash lockfile serta OS dan versi SDK dalam kunci cache agar cache lama terinvalidasi. Latihan simulasi lokal: test gagal -> build/distribusi skipped, hijau -> artefak app-1.2.3-abc1234.
