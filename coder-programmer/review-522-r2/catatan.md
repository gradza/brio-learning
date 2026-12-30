# Review 522 r2 — Offline-first konflik sinkronisasi (reviewId 402)

Latihan berkas nyata: `main.py` (stdlib, `python3 -S main.py` PASS, assert di dalam).

## Kuis

Soal: respons hilang timeout, operasi outbox dikirim ulang — cegah duplikat?

**Jawaban benar: opsi indeks 1** — Menyertakan idempotency key unik untuk setiap operasi outbox agar server mengenali dan mengabaikan pengiriman ulang yang sama. Latihan: delta lokal +3 digabung ke server 8 = 11, tombstone deleted=true tersinkron, retry key sama diabaikan.
