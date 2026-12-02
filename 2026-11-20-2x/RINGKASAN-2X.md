# Ringkasan Kurikulum 2x — 20 November 2026 — SEMUA MAHIR (16/16)

## Verifikasi akhir (getDashboard + getDayLessons 2026-11-20, dicek langsung)
- **todayDone: 16/16, history 2026-11-20: 16/16**
- **masteredTotal: 16, reviewsDue: 0, dueReviews: []**
- **completedTotal: 16, XP total: 2800, streak: 1, level: Pemula (14%, nextLevelAt 112)**
- Semua 16 pelajaran: `completed=true, mastered=true, roundsDone=3, quizCorrect=true, pendingReview=null`
- Per jalur (doneLessons hari ini): Fondasi 3, Frontend 3, Backend 3, Python 3, Mobile 1, DevOps 1, AI 1, System Design 1

Setiap pelajaran dituntaskan 3 putaran: putaran 1 (materi + latihan + kuis asli),
putaran 2 dan 3 (latihan BARU + kuis BARU dari `generateReviewRound` server).
Semua kuis dijawab benar (quizCorrect=true di semua putaran).

## Per pelajaran

### L1 — Cara Komputer Menjalankan Program (Fondasi) — 3/3, mahir
- R1 (kuis indeks 1): `lesson-01-cpu-memori/` di folder 2026-11-20 (ronde 1) + v2 di 2026-11-20-r2.
- R2 (reviewId 20, kuis indeks 1, a=10): `review2_skor_game.py` — skor game: urutan asli 25, urutan diubah 20; prediksi cocok.
- R3 (reviewId 30, kuis indeks 0, b=15): `review3_loop.py` — loop [4,7,2] total 13; variasi [4,7,2,10]*2 = 46; refleksi RAM hilang saat listrik mati.

### L2 — HTML Semantik dan Aksesibilitas (Frontend) — 3/3, mahir
- R1 (kuis indeks 0, `<main>`): profil HTML di folder 2026-11-20.
- R2 (reviewId 19, kuis indeks 2, alt=""): `review2_artikel-semantik.html` — artikel blog: h1=1, main=1, 2 section, figure, aside, skip link; semua img ber-alt.
- R3 (reviewId 29, kuis indeks 2, `<article>`): `review3_artikel.html` — artikel AI: h1=1, h2=3, h3=2, figure, alt kosong 1 (dekoratif), form komentar ber-label.

### L3 — HTTP dan REST API Dasar (Backend) — 3/3, mahir
- R1 (kuis indeks 1, GET): API JSONPlaceholder di folder 2026-11-20.
- R2 (reviewId 17, kuis indeks 1, 201 Created): `review2_crud_eksperimen.py` — GET /posts?userId=1 (200, 10 post), GET /posts (200, 100 post), POST 201 id 101, PUT 200, DELETE 200, 404 untuk /posts/9999 dan /users/999.
- R3 (reviewId 26, kuis indeks 1, 400 = permintaan klien bermasalah): `review3_curl.sh` — curl -i: GET /posts/1 200 (Content-Type application/json), POST 201 id 101, PUT 200, DELETE 200, GET /posts/9999 dan /post 404.

### L4 — Python Dasar: Variabel dan Kontrol Alur (Python) — 3/3, mahir
- R1 (kuis indeks 1, `if`): program nilai ujian di folder 2026-11-20.
- R2 (reviewId 18, kuis indeks 1, "B"): `review2_nilai_kelas.py` — Analisis Nilai Kelas: rata-rata 68.0, lulus 3, belum 2, 'Kelas Baik'.
- R3 (reviewId 28, kuis indeks 0, "Lulus"): `review3_penilaian.py` — Penilaian Kelas: (70.0, 3 lulus, 'Baik') dan tantangan (89.2, 5 lulus, 'Sangat Baik').

### L5 — Konsep Aplikasi Mobile (Mobile) — 3/3, mahir
- R1 (kuis indeks 1): tabel perbandingan 3 aplikasi di folder 2026-11-20.
- R2 (reviewId 1): `review2_rekomendasi-klien.md` — rekomendasi untuk 3 klien: game indie Native, UMKM kuliner cross-platform, rumah sakit Native Android.
- R3 (reviewId 4): `review3_matriks-keputusan.md` — matriks keputusan UMKM kuliner: cross-platform (Flutter) menang 23/25.
- Kuis R2/R3: quizCorrect=true (dashboard); jawaban spesifik tidak tercatat di laporan agen — tidak dikarang di sini.

### L6 — Terminal dan Linux Dasar (DevOps) — 3/3, mahir
- R1 (kuis indeks 1, `ls`): latihan terminal di folder 2026-11-20.
- R2 (reviewId 7): `review2_catatan.md` + `review2_log-terminal.txt` — misi merapikan folder lab-organisasi: mkdir -p, mv, cp, cd -; semua perintah benar-benar dijalankan.
- R3 (reviewId tidak tercatat di file; dari urutan ID global yang tersisa kemungkinan 8): `review3_log-terminal.txt` — latihan-terminal-3: mkdir -p, mv, cp, ls -R; semua perintah benar-benar dijalankan.

### L7 — Python untuk AI: NumPy (AI & ML) — 3/3, mahir
- R1 (kuis indeks 0): NumPy dasar di folder 2026-11-20.
- R2 (reviewId 9): `review2_suhu_numpy.py` + `review2_hasil.txt` — suhu 3x7: rata-rata per minggu [30.29, 31.43, 29.29], std 2.6247, 5 hari > 32 C, transpose (7,3).
- R3 (reviewId 10): `review3_langkah_numpy.py` + `review3_hasil.txt` — langkah 3x7: total 211.600 langkah, 10/21 hari mencapai target >= 10.000, reshape (7,3) tanpa ubah total.

### L8 — Membaca Dokumentasi dan Source Code (System Design) — 3/3, mahir
- R1 (kuis indeks 0): analisis repo psf/requests di folder 2026-11-20.
- R2 (reviewId 11): `review2_analisis-dateutil-parse.md` + `review2_verifikasi_dateutil.py` — dateutil `parse()`: normal, fuzzy, error 2026-02-30, dan celah dokumentasi: 'WIB' hanya memicu UnknownTimezoneWarning lalu mengembalikan datetime naif (dibuktikan dengan kode asli).
- R3 (reviewId 16): `review3_analisis-semver-parse.md` — python-semver `Version.parse`: tarball asli diunduh dari GitHub, `version.py` 900 baris ditelusuri.

### L9 — Cara Komputer Menjalankan Program, varian (Fondasi) — 3/3, mahir
- R1 (kuis indeks 1): `lesson-09-cara-komputer-menjalankan-program/r1_program.py` (5 baris: Melatix, 24, Jakarta, umur 5 thn lagi 29) + `r1_instruksi_teh.txt` (5 langkah teh rinci). Dijalankan, output terverifikasi.
- R2 (reviewId 21, kuis indeks 1): `review2_cpu_debugger.py` — simulator CPU alamat 0-4: (20-5)x2 = 30; bug urutan (KALI dulu) = 35.
- R3 (reviewId 31, kuis indeks 2): `review3_kasir_buku.py` — kasir: total 90000 -> diskon 10000 -> 80000, kembalian dari 100000 = 20000; tabel pelacakan fetch-decode-execute.

### L10 — Variabel, Tipe Data, dan Operator (Fondasi) — 3/3, mahir
- R1 (kuis indeks 0): `lesson-10-variabel-tipe-data-operator/r1_diskon.py` — Budi 150000 -> diskon 30000, bayar 120000; Sari 80000 -> diskon 0.
- R2 (reviewId 24, kuis indeks 2, TypeError): `review2_beasiswa.py` — Alya (rata 90, hadir 95) lulus + beasiswa + Istimewa; Budi (rata 60) tidak lulus.
- R3 (reviewId 32, kuis indeks 1, False): `review3_kasir_pintar.py` — Kasir Toko Buku Pintar: Alya 4x75000 member -> 225000 Reguler; Budi 1x50000 non-member -> 65000 Hemat.

### L11 — HTML Semantik dan Aksesibilitas untuk Pemula (Frontend) — 3/3, mahir
- R1 (kuis indeks 1, `<main>`): `lesson-11-html-semantik-aksesibilitas/r1_index.html` — 3 section, 1 h1, 3 label; terverifikasi ulang dengan grep.
- R2 (reviewId 23, kuis indeks 1, kosongkan alt): `review2_artikel.html` — artikel internet: h1=1, 3 section, 4 h2, figure, alt kosong 1 (dekoratif), skip link.
- R3 (reviewId 27, kuis indeks 2, alt=""): `review3_artikel.html` — 2 artikel (Git, Docker): h1=1, h2=3, h3=2, figure, alt kosong 1, form fieldset/legend.

### L12 — CSS Layout: Flexbox dan Grid (Frontend) — 3/3, mahir
- R1 (kuis indeks 1, justify-content): `lesson-12-css-flexbox-grid/r1_index.html` — 6 kartu, flex + grid, repeat(3,1fr) -> repeat(2,1fr) di 640px; terverifikasi ulang.
- R2 (reviewId 22, kuis indeks 1, align-items): `review2_katalog.html` — katalog 7 produk (1 unggulan span 2), Grid auto-fit minmax(220px,1fr), tombol rata bawah.
- R3 (reviewId 25, kuis indeks 1, Grid + grid-template-areas): `review3_dashboard.html` — dashboard: areas header/sidebar/konten/footer, 4 kartu (1 unggulan span 2), Flexbox judul+badge, media query 768px satu kolom.

### L13 — HTTP dan REST API Dasar (Backend) — 3/3, mahir
- R1 (kuis indeks 2, GET): `lesson-13-http-rest-api/r1_catatan-api.md` + JSON: GET /posts/1 200 (292 byte), GET /users 200 (10 user, Leanne Graham); tabel 5 endpoint toko buku.
- R2 (reviewId 5, kuis indeks 1, 201 Created): `review2_crud.py` — CRUD lengkap: POST 201 id 101, PUT 200, PATCH 200, DELETE 200, GET /posts/999999 404, POST /post-salah 404; perbaikan 3 endpoint non-RESTful.
- R3 (reviewId 14, kuis indeks 0, DELETE /books/12): `review3_crud.py` — siklus hidup: POST 201, PATCH 200, PUT 200, DELETE 200, GET setelah DELETE tetap 200 (JSONPlaceholder tidak benar-benar menghapus — dicatat jujur), 404 untuk /posts/999999 dan /postingan; tabel method/URL/status.

### L14 — Server Pertama dengan Node.js dan Express (Backend) — 3/3, mahir
- R1 (kuis indeks 1, app.listen): `lesson-14-node-express/r1_server.js` — Node v24.22.1: GET / 200, GET /produk 200 (3 produk), GET /produk/2 200, GET /produk/99 404.
- R2 (reviewId 2, kuis indeks 1, req.query.kategori): `review2_perpustakaan/server.js` — 5 buku: /api/status 200, filter kategori FIKSI 3 buku, filter penulis andrea 1 buku, /api/buku/99 404, rute salah 404.
- R3 (reviewId 15, kuis indeks 2, req.params vs req.query): `review3_toko/server.js` — toko buku + middleware log: GET / 200 (5 buku), /buku?kategori=Fiksi 3 buku, /buku?penulis=Andrea 1 buku, /buku/999 404, /buku/2 200; log mencatat 5 request.

### L15 — Python Dasar: Variabel dan Kontrol Alur (Python) — 3/3, mahir
- R1 (kuis indeks 1, elif): `lesson-15-python-dasar/r1_kategori_umur.py` — umur 10 anak, 16 remaja, 25 dewasa; hitung mundur 5->1.
- R2 (reviewId 6, kuis indeks 1, total=10): `review2_kalkulator.py` — Kalkulator Nilai Akhir: 90/85/80 -> 255, rata 85.0, B, Lulus; 50/55 -> 52.5, D, Remedial; validasi 120 ditolak lalu 70 diterima.
- R3 (reviewId 13, kuis indeks 1, total=20): `review3_kasir.py` — Kasir Diskon Bertingkat: 110000 -> diskon 5% bayar 104500; 550000 -> 20% bayar 440000; 50000 tanpa diskon; harga 0/-10 dilewati (continue).

### L16 — Fungsi, List, dan Dict di Python (Python) — 3/3, mahir
- R1 (kuis indeks 1, siswa["umur"]): `lesson-16-python-fungsi-list-dict/r1_siswa.py` — Alya 85.0/90, Budi 71.0/75, Citra 91.7/95; tambah Dedi 83.7/90.
- R2 (reviewId 3, kuis indeks 1, 70): `review2_laporan.py` — laporan kelas: terbaik Gita 94.00, lulus 4/5 (Fajar 72.67 Belum Lulus).
- R3 (reviewId 12, kuis indeks 1, [80, 90, 100]): `review3_laporan.py` — laporan + kelas + juara: juara Kirana 93.67, Lukman 70.00 Remedial, siswa nilai kosong -> rata 0, Remedial, tidak error.

## Catatan penting / kekurangan
- **Top-up 2x hari ini hanya mencakup 4 jalur.** Fondasi, Frontend, Backend, dan Python masing-masing punya 3 pelajaran hari ini (1 pelajaran asli + 2 top-up: misalnya Fondasi = L1, L9, L10). **Mobile, DevOps, AI & ML, dan System Design & Karier TIDAK punya pelajaran kedua hari ini** — mereka hanya punya 1 pelajaran (L5, L6, L7, L8). Ini kekurangan top-up 2x, bukan kesalahan pengerjaan: tidak ada pelajaran yang dikarang untuk keempat jalur itu di Space.
- Dua gangguan jaringan sesaat saat mengerjakan L13 putaran 2 (TimeoutError pada POST pertama) dan L3 putaran 3 di pekerjaan sebelumnya — keduanya diatasi dengan retry 3x dan rerun berhasil; tidak ada angka yang dikarang.
- L16 putaran 2: asersi awal saya salah hitung (Fajar 72.67 < 75 jadi tidak lulus) — diperbaiki sebelum penandaan selesai; hasil akhir yang dilaporkan adalah yang benar.
- L14 putaran 2: filter `?penulis=tere` mengembalikan 0 buku karena tidak ada penulis bernama Tere di data — itu perilaku filter yang benar, bukan bug; diuji ulang dengan `?penulis=andrea` (1 buku).
- L13 putaran 3: GET /posts/1 setelah DELETE tetap 200 karena JSONPlaceholder adalah API latihan yang tidak benar-benar menghapus data — dicatat jujur di file, bukan disembunyikan.
- Subagent untuk pelajaran 1–4, 9–12, dan 13–16 tidak memiliki tool `artifact.invoke_action` di sesinya, jadi penandaan di Space dan generate review round untuk kelompok itu dilakukan oleh agen induk (saya) setelah latihan mereka diverifikasi ulang dengan menjalankan kodenya. Latihan review buatan mereka untuk 1–4 tidak dipakai karena berbeda substansi dari latihan baru server — latihan server yang asli dikerjakan ulang oleh saya.

## File
Semua file latihan ada di `~/workspace/brio-belajar/2026-11-20-2x/` (per pelajaran `lesson-01-...` sampai `lesson-16-...`), plus ringkasan per kelompok (`RINGKASAN-01-04-PUTARAN-2-3.md`, `RINGKASAN-9-12-PUTARAN-1.md`, `RINGKASAN-13-16-PUTARAN-1.md`) dan ringkasan ini.

## Addendum — latihan tambahan dari sesi subagent paralel (2026-11-20 ~17:00 WIB)
Sesi subagent paralel yang berangkat dari konteks lama sempat mengira pelajaran
1–4 dan 9–16 belum selesai (cek DB read-only mereka mengenai state lama) dan
mengerjakan latihan review tambahan sebagai file nyata — semuanya dijalankan
dan terverifikasi, tetapi BUKAN latihan server dan TIDAK dibutuhkan untuk status
mahir di atas (yang sudah 16/16 terverifikasi live via getDashboard):
- L1: `review2_cpu_simulator.py` (hasil1=75, hasil2=150), `review3_cpu_loop.py` (6!=720, jumlah 1..20=210).
- L2: `review2_artikel.html`, `review3_jadwal.html` (pemeriksa aksesibilitas LULUS).
- L3: `review2_api.py` (5/5 lulus), `review3_api.py` (5/5 lulus, POST /comments 201 id 501).
- L4: `review2_parkir.py` (5 unittest lulus), `review3_ongkir.py` (7 unittest lulus).
File-file ini disimpan sebagai latihan pengayaan; penandaan mahir tetap mengacu
pada latihan server di atas dan dashboard live (todayDone 16/16, masteredTotal 16,
reviewsDue 0, XP 2800, streak 1).
