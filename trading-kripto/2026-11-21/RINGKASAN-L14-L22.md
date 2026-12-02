# RINGKASAN — Trading Kripto 2026-11-21: L14 + L22 (Multi-Timeframe & Sistem Trading)

Tanggal kerja: Sabtu 2026-11-21. Semua latihan paper trading, data nyata
klines publik Binance dari `data/*.json` (tidak ada unduhan ulang, tanpa
API key, tanpa order, tanpa wallet).

## Status per pelajaran (file)

| Pelajaran | Putaran 1 | Putaran 2 | Putaran 3 |
|---|---|---|---|
| L14 Pasangan Timeframe (id 14) | ✅ selesai | ✅ selesai | ✅ selesai |
| L22 Bias HTF (id 22) | ✅ selesai | ✅ selesai | ✅ selesai |

Semua 6 latihan dikerjakan sebagai skrip Python nyata + file hasil.
Semua angka di file hasil berasal dari eksekusi skrip atas data nyata.

## L14 — Pasangan Timeframe yang Koheren (id 14)

- R1: `lesson-14-pasangan-timeframe/r1_peta_timeframe.py` + `r1_hasil.txt`
  Tiga peta BTC/USDT: scalping M15/M5/M1, day H4/H1/M15, swing D1/H4/H1.
  Hasil: D1/H4/H1/M5 BEARISH (LH+LL, harga di bawah EMA 200), M15
  NETRAL-BEARISH (choppy). Ketiga peta SELARAS arah besar (bearish).
  Close BTC ~58.310 vs EMA 200 D1 72.455 (-19,5%).
  CATATAN JUJUR: data M1 tidak diunduh — M5 dipakai sebagai TF terendah
  peta scalping (rasio M15→M5 = 3x, di bawah ideal 4–6x).
  Kuis R1: indeks **1** — "D1/H4/H1 dengan D1 sebagai bias dan H1 sebagai
  eksekusi" — BENAR (cocok dengan `quizAnswer: 1` di lessons JSON).
- R2: `review2_rasio_dan_positional.py` + `review2_hasil.txt`
  Uji rasio 4–6x tiap peta (day & swing KOHEREN; scalping 3x dan
  positional W1→D1 7x tidak ideal) + peta positional W1/D1/H4.
  W1: NETRAL-BEARISH — harga di bawah EMA 200 W1 (69.125) tapi struktur
  W1 masih HH+HL, jadi belum konfirmasi penuh downtrend mingguan.
  Kuis R2 (mandiri): indeks **1** — D1/H1/M15 tanpa H4 bermasalah karena
  rasio 24x, H1 penuh noise; perlu H4 sebagai jembatan.
- R3: `review3_stabilitas_jendela.py` + `review3_hasil.txt`
  Data dipotong di 2026-11-21 02:00 WIB (±8 jam terakhir dibuang):
  D1/H4/H1 tetap BEARISH (SAMA); M15 berubah NETRAL-BEARISH→BEARISH dan
  M5 BEARISH→NETRAL-BEARISH — TF rendah bergerak lebih cepat, sesuai materi.
  Kuis R3 (mandiri): indeks **1** — D1 naik + H1 turun tajam = bisa jadi
  pullback; tulis peran tiap TF, tunggu H4 selaras.

## L22 — Menentukan Bias HTF: Struktur Pasar + EMA 200 (id 22)

- R1: `lesson-22-bias-htf/r1_bias_htf.py` + `r1_hasil.txt`
  Bias HTF D1: BTC **BEARISH** (LH 81.196 tgl 4 Nov, LL 62.006 tgl 15 Nov,
  close 58.317 di bawah EMA 200 72.455, -19,5%); ETH **NETRAL-BEARISH**
  (struktur campuran, close 1.609 di bawah EMA 200 2.163, -25,6%);
  SOL **BEARISH** (LH 98,14, LL 67,41, close 67,85 di bawah EMA 200
  89,41, -24,1%). Skenario pembatalan tiap aset tertulis di file hasil.
  CATATAN JUJUR: D1 hanya 120 candle (< 200) sehingga EMA 200 D1 adalah
  APROKSIMASI (seed close pertama).
  Kuis R1: indeks **0** — "Harga D1 membuat HH/HL dan berada di atas
  EMA 200" — BENAR (cocok dengan `quizAnswer: 0` di lessons JSON).
- R2: `review2_bias_h4.py` + `review2_hasil.txt`
  Bias H4 (EMA 200 penuh 200 candle): BTC BEARISH, ETH BEARISH,
  SOL NETRAL-BEARISH — ketiganya SELARAS arah dengan bias D1 R1
  (sama-sama condong bearish; derajat berbeda).
  Kuis R2 (mandiri): indeks **1** — struktur HH/HL tapi harga di bawah
  EMA 200 = bias campuran; tunggu konfirmasi / kurangi ukuran posisi.
- R3: `review3_bias_berubah.py` + `review3_hasil.txt`
  Bias D1 jendela lama (100 candle pertama, s/d 1 Nov): ketiga aset
  NETRAL (harga di atas EMA 200 saat itu, struktur sudah LH+LL) —
  BERUBAH vs sekarang: rezim berganti dari netral ke bearish selama
  November. W1 BTC: struktur masih HH+HL, harga di bawah EMA 200/50 —
  campuran, tidak membatalkan D1.
  Kuis R3 (mandiri): indeks **1** — CHoCH ditegaskan oleh LH lalu LL
  berikutnya + gagal retest di atas level yang ditembus.

## ⚠️ BLOKIR: aksi Space TIDAK bisa dipanggil dari sesi subagent ini

Yang gagal: `artifact.invoke_action` (completeLesson, generateReviewRound,
completeReviewRound) untuk slug `trading-kripto`.
Penyebab persis: namespace `artifact` yang ter-load di subagent ini hanya
menyediakan `restore`, `share`, `unshare` — TIDAK ada `invoke_action`.
Pencarian di skills (`/opt/muse/skills/`, custom-skills) dan
`/opt/hatch/bin/` tidak menemukan jalur lain untuk memanggil aksi Space.
AGENTS.md Space (`~/workspace/ts-spaces/trading-kripto/AGENTS.md`)
melarang menyentuh `app.db` langsung (sqlite/script), jadi penandaan
manual via database TIDAK dilakukan.

Yang perlu dilakukan koordinator (main agent) di Space `trading-kripto`:
1. `completeLesson {lessonId: 14, quizCorrect: true}` — kuis R1 indeks 1.
2. `completeLesson {lessonId: 22, quizCorrect: true}` — kuis R1 indeks 0.
3. `generateReviewRound {lessonId: 14}` → catat reviewId putaran 2,
   kerjakan latihan/kuis resmi Space (latihan R2/R3 di file ini adalah
   variasi mandiri karena latihan resmi tidak bisa diambil), lalu
   `completeReviewRound {reviewId, quizCorrect: true}`.
4. Ulangi langkah 3 untuk putaran 3 L14, lalu putaran 2 dan 3 L22.
   Jawaban kuis mandiri R2/R3 (indeks 1 untuk keempatnya) HANYA berlaku
   untuk kuis buatan di file ini — kuis resmi Space bisa berbeda, jadi
   JANGAN menandai completeReviewRound berdasarkan jawaban ini tanpa
   membaca kuis resmi yang dikembalikan generateReviewRound.
5. `reviewId` putaran 2/3 L14 dan L22: TIDAK DIKETAHUI (generateReviewRound
   belum pernah terpanggil) — koordinator harus mengambilnya dari hasil
   generateReviewRound.

Konfirmasi Space (completed/mastered): BELUM ADA — menunggu koordinator
menjalankan 5 langkah di atas. File latihan 3 putaran per pelajaran
sudah lengkap dan terverifikasi dari data nyata.
