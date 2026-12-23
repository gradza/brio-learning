# Coder & Programmer — review 497-504 ronde 2+3 — Pelajaran 513–528

Batch review: 497 Kompilator/Runtime, 498 Profiling Duplikat,
499 PWA Offline, 500 Arsitektur Frontend, 501 OWASP API,
502 Load Balancer/Stateless, 503 FastAPI, 504 ETL.
Set 22 Des terbit id 513-528 (16 pelajaran, 2 per track x 8 track,
varian topik yang sama dengan 497-512).

- Ronde 2: review id 353-360, berkas `review-<id>-r2/main.py`
  (+ pendukung), uji run 8/8 lulus (diverifikasi ulang parent),
  kuis benar 8/8.
- Ronde 3: review id 361-368, berkas `review-<id>-r3/main.py`
  (+ pendukung), uji run 8/8 lulus, kuis benar 8/8, Mahir.
  Koreksi parent: 498 r3 awalnya menghilangkan normalisasi
  strip().lower() — diperbaiki, oracle 300 daftar seed 42 tetap
  persis, ' [EMAIL-REDACTED] ' vs '[EMAIL-REDACTED]' kini duplikat.
- Set 22 Des: `lesson-513-...` s.d. `lesson-528-...`, uji run
  16/16 lulus, kuis benar 16/16, ditandai selesai.

Bukti nyata pilihan: deploy-test jalan dari cwd lain + dependensi
disembunyikan -> ModuleNotFoundError (497); duplikat 6000 unik
lama 244,6 ms vs baru 0,86 ms, oracle 300 (498 r3); SW harness
Node menjalankan service worker asli, navigate offline ->
offline.html, POST/API tak masuk cache (499 r3); deep import
5x+siklus -> 0 (500 r3); matriks serangan dokumen bocor di versi
rentan, tertutup di versi aman (501 r3); session lokal 4/6 gagal
vs store bersama 6/6 (502 r3); ETL 14 = 9 bersih + 2 karantina
+ 3 duplikat, hash identik 2x jalan, .tmp sampah tak berpengaruh
(504 r3); 2 server HTTP stdlib round robin A,B,A,B (518).

Catatan jujur pengganti/simulasi:
- 503 r2/r3 + 519: FastAPI/pydantic tidak terpasang
  (ModuleNotFoundError terverifikasi) — pengganti stdlib peniru
  validasi 422 + penyaringan response_model; kode FastAPI asli
  disimpan, belum dijalankan.
- 499/515 PWA: harness simulasi/Node, tanpa DevTools/browser;
  registrasi/lifecycle SW asli belum terbukti. Ikon manifest 515
  baru dirujuk, PNG belum dibuat.
- 500: ukuran chunk model byte eksplisit, bukan output bundler.
- 524 biaya cloud + 522/525/526 data: simulasi berlabel;
  527 tanpa CONTRIBUTING lokal, rencana saja tanpa PR;
  528 baca ulang kritis sendiri, bukan teman manusia.

Verifikasi Space `coder-programmer` getdashboard:
- Sebelum: completedTotal 192, masteredTotal 176, reviewsDue 8
  (497-504), todayDone 0/16, XP 32000, streak 6.
- Sesudah: completedTotal 208 (+16 set 22 Des), masteredTotal
  184 (+8, 497-504 Mahir), reviewsDue 8 (batch baru 505-512),
  todayDone 16/16, XP 34000 (+2000), streak 7.
- Angka pelajaran (208 selesai, 184 Mahir) terpisah dari total
  topik kurikulum 128 (16 topik x 8 track); pelajaran adalah
  varian berulang, bukan topik baru.
