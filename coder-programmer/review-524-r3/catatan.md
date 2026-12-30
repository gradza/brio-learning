# Review 524 r3 — Eksperimen penghematan cloud aman (reviewId 412)

Latihan berkas nyata: `main.py` (stdlib, `python3 -S main.py` PASS, assert di dalam).

## Kuis

Soal: replica standby CPU 3%, RTO 15 menit — keputusan optimasi?

**Jawaban benar: opsi indeks 2** — Jangan menilai dari CPU saja; uji failover dan ukur RTO serta beban saat replica dipromosikan, lalu pertimbangkan ukuran atau arsitektur standby yang lebih murah tetapi tetap memenuhi target RTO. Latihan: eksperimen pertama staging jadwal mati, hemat ~$182,62/bln.
