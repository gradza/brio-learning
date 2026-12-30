# Review 522 r3 — Offline-first daftar belanja bersama (reviewId 410)

Latihan berkas nyata: `main.py` (stdlib, `python3 -S main.py` PASS, assert di dalam).

## Kuis

Soal: timeout tetapi server sudah menyimpan — retry teraman?

**Jawaban benar: opsi indeks 2** — Mengirim ulang dengan idempotencyKey yang sama agar server dapat mengenali dan menduplikasi tidak terjadi. Latihan: A edit 2->5 vs B hapus, konflik version usang, pilihan Pertahankan di Server tercatat.
