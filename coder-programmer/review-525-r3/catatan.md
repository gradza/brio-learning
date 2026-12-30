# Review 525 r3 — MLOps canary v1.5 (reviewId 413)

Latihan berkas nyata: `main.py` (stdlib, `python3 -S main.py` PASS, assert di dalam).

## Kuis

Soal: distribusi fitur sama tetapi akurasi fraud turun karena pola berubah — diagnosis?

**Jawaban benar: opsi indeks 2** — Concept drift — hubungan antara fitur dan label telah berubah, jadi kumpulkan data berlabel terbaru untuk evaluasi dan pelatihan ulang. Latihan: akurasi turun 3,5 lalu 4,2 poin, p95 >300ms, PSI >0,20 -> rollback.
