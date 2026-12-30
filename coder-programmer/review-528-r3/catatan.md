# Review 528 r3 — Audit runbook & mentoring (reviewId 416)

Latihan berkas nyata: `main.py` (stdlib, `python3 -S main.py` PASS, assert di dalam).

## Kuis

Soal: 'Restart service bila perlu, pastikan normal' — perbaikan paling actionable?

**Jawaban benar: opsi indeks 1** — Menggantinya dengan kriteria yang teramati, tindakan yang spesifik, dan verifikasi yang jelas, misalnya health check gagal dua kali -> restart tercantum -> healthy dalam dua menit, jika tidak eskalasi on-call. Latihan: tulis ulang runbook + 3 pertanyaan diagnostik; simulasi pembaca sendiri, bukan rekan nyata.
