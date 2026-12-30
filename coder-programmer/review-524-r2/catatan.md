# Review 524 r2 — Optimasi biaya cloud (reviewId 404)

Latihan berkas nyata: `main.py` (stdlib, `python3 -S main.py` PASS, assert di dalam).

## Kuis

Soal: baseline 10 instance, promosi 30 — strategi biaya?

**Jawaban benar: opsi indeks 2** — Membeli komitmen untuk 10 instance baseline, lalu memakai on-demand dengan autoscaling untuk tambahan 20 instance saat promosi. Latihan: hemat ~$148,21/bln; db-prod (mem 91%) dan batch-billing (p99 95%) dipertahankan.
