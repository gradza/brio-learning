# Review 523 r2 — SRE error budget (reviewId 403)

Latihan berkas nyata: `main.py` (stdlib, `python3 -S main.py` PASS, assert di dalam).

## Kuis

Soal: SLO belum dilanggar tetapi 90% budget habis dalam 3 hari — keputusan?

**Jawaban benar: opsi indeks 2** — Menghentikan sementara rilis berisiko, memprioritaskan perbaikan keandalan, dan menginvestigasi penyebab burn rate yang tinggi. Latihan: budget 2.000 request, terpakai 1.800, sisa 200 (10%) -> NO-GO rilis checkout.
