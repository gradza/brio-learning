# Rencana Belajar Hari 1 — Trading Kripto (Jumat 2026-11-20, malam WIB)

Disusun: Jumat 2026-11-20 malam (WIB), sebelum patroli Pemantau 20:50 WIB
dan cek Manager 22:08 WIB — keduanya pertama kali mengawasi Trading Kripto
sebagai space ke-3.

## Status saat disusun

- Space Trading Kripto sudah jadi dan terverifikasi; kurikulum dipangkas
  atas permintaan Melatix menjadi **64 topik (8 jalur × 8 topik),
  8 pelajaran/hari, selesai ~8 hari**. 45 topik yang dicoret tercatat
  sebagai "Pendalaman (opsional)" per jalur di tab Pustaka — tidak hilang.
- Pustaka Referensi: **26 referensi terverifikasi** (CCXT, Freqtrade,
  Jesse, HyperGrok, agiprolabs, Stoic, dan lainnya).
- **8 pelajaran hari pertama sudah ter-generate, BELUM dipelajari sama sekali
  (0/8).** Kalau tidak dimulai malam ini, besok pagi ada 8 pelajaran baru
  lagi (cron 05:01:40 WIB) — total tumpukan jadi 16 pelajaran Trading,
  ditambah 16 pelajaran Coder besok = 32 pelajaran dalam satu hari.

## 8 pelajaran hari pertama (2026-11-20)

1. Anatomi Candle
2. Zona Support/Resistance
3. HH/HL
4. Harga Dulu Baru Indikator
5. 1% Rule
6. Analisis Top-Down
7. Ekosistem Bot
8. Grok Resmi xAI

## Cara belajar (sesuai arahan Melatix: bertahap, rutin, sampai Mahir)

- Pola yang sama seperti Coder: tiap pelajaran **3 putaran** — putaran 1,
  lalu putaran 2 dan 3 dengan latihan + kuis BARU — sampai berstatus Mahir.
- Latihan sebagai file nyata di folder ini (analisis chart demo, perhitungan
  risk 1%, catatan strategi — tanpa uang asli).
- **Paper/testnet dulu, selalu.** Bot apapun mulai dari testnet, API key
  tanpa izin withdrawal, dan kill-switch. Tidak ada live dengan uang asli
  tanpa persetujuan Melatix.
- Kejujuran Grok: official xAI Grok BUKAN bot trading. Yang dicontoh adalah
  arsitekturnya (AI sebagai analis + risk engine deterministik + persetujuan
  manusia). Klaim profit viral tidak terverifikasi; scam bernama Grok adalah
  modul kewaspadaan.
- Tidak ada strategi Pine Script yang terbukti menguntungkan setelah biaya
  (ketujuh strategi kanonik yang diuji di BTCUSDT gagal out-of-sample) —
  jadi yang dipelajari adalah cara menguji strategi dengan benar
  (backtest jujur, walk-forward, paper trading), bukan janji profit.

## Target verifikasi

- Dashboard Space: todayDone 8/8, mastered 8/8, reviewsDue 0.
- File latihan tiap pelajaran ada di folder ini (putaran 1–3).
- Kalau tidak selesai semua malam ini: kerjakan sebanyak yang sempat
  sebelum 22:08 WIB, sisanya jadi prioritas pertama besok pagi SEBELUM
  set baru 05:01:40 WIB — dan laporkan jujur ke Melatix berapa yang
  tuntas, bukan diam-diam lanjut.

## Jadwal yang mengikat malam ini

- Patroli Pemantau: 2026-11-20 20:50 WIB (pertama kali mengawasi Trading).
- Laporan Manager Command Center: 2026-11-20 22:08 WIB (tiap 6 jam) —
  pertama kali memuat Trading. Kalau Day-1 masih 0/8 saat itu, Manager
  akan mencatat Trading di bawah 100% dan mem-push-nya.
- Set Trading besok: Sabtu 2026-11-21 05:01:40 WIB (cron
  `trading-kripto-daily-lessons`).
- Set Coder besok: Sabtu 2026-11-21 05:01:40 WIB, 16 pelajaran
  (lihat `~/workspace/brio-belajar/2026-11-21/RENCANA-2026-11-21.md`).
