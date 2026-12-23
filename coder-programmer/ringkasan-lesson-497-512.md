# Coder & Programmer — review 481-488 — Pelajaran 497–512

Review batch 481-488 (Greedy, Concurrency, Core Web Vitals, XSS/CSP,
Microservices, Observability, NumPy, pytest):
- Ronde 2: review id 321-328, berkas `review-<id>-r2/main.py` (+ HTML/JS/MD/
  CSV pendukung), uji run 8/8 lulus, kuis benar 8/8.
- Ronde 3: review id 329-336, berkas `review-<id>-r3/main.py`, uji run 8/8
  lulus, kuis benar 8/8, Mahir.
- Bukti nyata: oversell versi rentan teramati (482 r2 terjual 52/50 stok -2;
  r3 berhasil 27/25 stok -2), versi Lock bersih 5/5; pytest nyata 9.2.0
  (venv sementara) 15 tes r2 + 19 tes r3 lulus, r3 juga urutan dibalik;
  server observability lokal nyata (486 r2 /metrics 40 request, r3
  /internal/metrics 30 request error rate 10%).

Set 21 Des terbit, id 497-512 (2 per track, 8 track): berkas nyata
`lesson-<id>-*/main.py`, uji run 16/16 lulus, kuis benar 16/16.
FastAPI+Uvicorn nyata untuk 503 (/docs 200, pencarian, harga negatif 422).

Catatan jujur pengganti/simulasi:
- 483 r2/r3 + 499: tanpa DevTools/Lighthouse/browser di lingkungan ini;
  angka Core Web Vitals adalah model ber-asumsi eksplisit, cache PWA
  disimulasikan model dict meniru sw.js — bukan pengukuran browser.
- 505: workflow CI ditulis, pipeline disimulasikan lokal (bukan GitHub).
- 511: reproduksi bug + rencana PR di latihan lokal (bukan PR GitHub).
- 512: ADR 267 kata, cek mandiri mengapa/bagaimana/verifikasi; tinjauan
  teman/komunitas belum dilakukan.

Verifikasi Space `coder-programmer` getdashboard:
- Sebelum: completedTotal 176, masteredTotal 160, reviewsDue 8 (481-488),
  todayDone 0/16 (set 497-512 terbit), XP 29200, streak 5.
- Sesudah: completedTotal 192 (+16), masteredTotal 168 (+8), reviewsDue 8
  (batch baru 489-496), todayDone 16/16, XP 31200 (+2000), streak 6.
- Angka pelajaran (192 selesai, 168 Mahir) terpisah dari total topik
  kurikulum 128 (16 topik x 8 track); pelajaran adalah varian berulang.

Builder: `build_review_481_488_r2.py`, `build_review_481_488_r3.py`,
`build_lessons_497_504.py`, `build_lessons_505_512.py`.
