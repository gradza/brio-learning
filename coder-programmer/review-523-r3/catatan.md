# Review 523 r3 — SRE insiden pembayaran (reviewId 411)

Latihan berkas nyata: `main.py` (stdlib, `python3 -S main.py` PASS, assert di dalam).

## Kuis

Soal: 80% error budget habis dalam 7 hari — keputusan SRE?

**Jawaban benar: opsi indeks 1** — Menunda rilis berisiko dan memprioritaskan perbaikan keandalan hingga laju konsumsi error budget kembali aman. Latihan: budget 1.000, terpakai 1.100 (110%), rollback, freeze rilis berisiko.
