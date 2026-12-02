# Forward-Test Cron — MK-Daily (DRAFT, belum diinstal)

Status: DIHENTIKAN 23 Nov 2026 22:42 WIB atas keputusan Melatix (hemat token;
backtest 1Dutc konklusif negatif — semua varian avg R ≤ 0). Cron forward-test
+ eval DINONAKTIFKAN (bukan dihapus; bisa diaktifkan lagi). Metode tidak
pernah terdaftar di Space (run pertama belum sempat jalan).
**BUG BATAS HARI DIPERBAIKI 23 Nov 2026 ~22:20 WIB:** scanner + backtest memakai
`bar=1Dutc` (00:00 UTC = 07:00 WIB), bukan `1D` (00:00 UTC+8, close 23:00 WIB).
Sinyal scan pertama (FIL, FLOKI) INVALID — tidak masuk ledger. Scan ulang
23 Nov 22:15 WIB (1Dutc): sinyal baru WLD + JTO (lihat runs/20261123-2215.json).
**Backtest ulang 1Dutc (7 varian): SEMUA avg R ≤ ~0 — putusan lama "LANJUT
BERSYARAT" DICABUT, putusan baru: BERHENTI (tidak terbukti).** TP 1,5R
(atas arahan Melatix 22:17 WIB) adalah varian terbaik tapi hanya impas
(+0,0006R, t=+0,01; negatif setelah fee) — bukan bukti profit. Detail:
BACKTEST-REPORT.md (revisi 1Dutc). **Konfigurasi forward test TETAP base
TP 2R seperti post** (tidak diubah berdasarkan backtest ini); keputusan
lanjut/tidaknya forward test ada di Melatix setelah perbaikan diverifikasi.
Metode BELUM terdaftar di Space "Uji Metode Trading" — cron forward-test
mendaftarkannya dulu via `addmethod` pada run pertamanya (lihat langkah 2),
lalu memakai slug/id yang dikembalikan. Parent mengonfirmasi registrasi
sebelum instalasi.

## Cron yang direncanakan

- **id:** `mk-daily-forward-test`
- **owner:** `goal:trading-kripto-space-and-curriculum`
- **schedule:** daily ~07:05 WIB (tepat setelah daily close 07:00 WIB)
- **title:** MK-Daily forward test — daily paper scan
- **durasi:** 1 minggu dari run pertama (~24 Nov – 1 Des 2026), lalu evaluasi

## Body cron A — forward test (harian 07:05 WIB)

```
Tugas: jalankan forward test kertas metode trading harian mkbijaksana #2
(MK-Daily, daily bullish engulfing, spot).

1. Jalankan scanner:
   cd ~/workspace/brio-belajar/trading-kripto/mk-method-daily && python3 daily_scan.py --paper
   Script ini (tanpa API key, data publik OKX spot + CoinGecko):
   - universe top-200 CoinGecko, pasangan spot USDT OKX
   - cek engulfing bullish harian STRICT pada candle daily terakhir yang sudah
     close (07:00 WIB); tanpa batas jumlah sinyal/posisi (aturan maks 2 posisi
     di post adalah untuk manusia, bukan bot — Melatix 23 Nov 22:26 WIB)
   - entry = close candle sinyal; SL = low candle sinyal; TP = 2R
   - update paper_ledger.json (pending fill 24j, TP 2R / SL / timeout 14 hari)
   - tambah log harian paper-log-YYYY-MM-DD.md

2. Catat juga setiap paper trade ke Space "Uji Metode Trading"
   (slug: uji-metode-trading) via artifact.invoke_action:
   - Metode BELUM terdaftar: PERTAMA cek lewat getoverview apakah metode
     "mkbijaksana — Engulfing Harian (1D, Spot)" sudah ada.
     Bila BELUM ada, daftarkan via addmethod dengan:
       name: "mkbijaksana — Engulfing Harian (1D, Spot)"
       description: "Metode #2 dari @mkbijaksana (Tips trading buat karyawan #1):
         spot, long only, daily bullish engulfing; SL di bawah low candle;
         close saat cuan 2x risiko; tanpa batas posisi (bot). Scanner + forward test
         paper sejak 24 Nov 2026."
       rules_summary: "Screening: seluruh pasangan spot USDT top-200 CoinGecko
         di OKX. Entry: candle daily bullish engulfing STRICT (candle sebelumnya
         merah, candle sinyal hijau, open <= close sebelumnya, close >= open
         sebelumnya); tanpa batas jumlah sinyal/posisi (bot; aturan maks 2 di
         post adalah untuk manusia). Entry buy di
         close candle sinyal. SL: low candle sinyal. TP: 2R. Timeout 14 hari
         close di harga pasar."
     Simpan method slug/id yang dikembalikan; catat di FORWARD-TEST-CRON.md
     agar run berikutnya memakai yang sudah ada dan tidak mendaftar ganda.
   - Sinyal baru -> openposition (method_slug/id, symbol, direction "long",
     signal_time ISO UTC berakhiran Z, entry_price, sl_price, tp_price).
     Simpan id posisi Space yang dikembalikan di space_position_ids.json,
     dipetakan dari id posisi ledger.
   - Posisi close -> closeposition (id dari mapping, exit_price, exit_time,
     exit_reason: "tp" bila kena TP, "sl" bila kena SL, "expired" bila
     timeout 14 hari). Bila mapping hilang, cari dulu lewat listpositions
     sebelum membuat ganda.
   - Jangan mencatat trade yang sama dua kali; jangan membuat posisi tanpa
     sinyal scanner yang nyata.

3. Laporkan ke chat utama HANYA bila ada sinyal baru, fill, atau close:
   token, arah LONG, entry, SL, TP, hasil dalam R.
   Bila tidak ada event baru, cukup catat di log harian (jangan spam chat).
   Catat pengamatan ke ~/memory/YYYY-MM-DD.md.

Aturan keras: rekomendasi + paper ledger saja. TIDAK ada real trading,
TIDAK ada API key, TIDAK ada order, TIDAK ada deposit.
Durasi forward test: 1 minggu (24 Nov – 1 Des 2026). Evaluasi akhir +
penghentian cron dilakukan oleh cron mk-daily-forward-test-eval
(1 Des 07:30 WIB) — cron ini tidak perlu membuat laporan akhir sendiri.
```

## Body cron B — evaluasi (runonce 1 Des 2026 07:30 WIB)

- **id:** `mk-daily-forward-test-eval`
- **owner:** `goal:trading-kripto-space-and-curriculum`
- **schedule:** runonce 2026-12-01T07:30 Asia/Jakarta
- **title:** MK-Daily forward test — evaluasi 1 minggu

```
Tugas: evaluasi akhir forward test kertas metode mkbijaksana #2 (MK-Daily)
setelah 1 minggu berjalan, lalu hentikan cron-nya.

1. Baca hasil forward test:
   - paper ledger: ~/workspace/brio-belajar/trading-kripto/mk-method-daily/paper_ledger.json
     dan log harian paper-log-*.md
   - statistik Space "Uji Metode Trading" (slug uji-metode-trading) via
     artifact.invoke_action getoverview, dan getmethodstats untuk metode
     "mkbijaksana — Engulfing Harian (1D, Spot)"
2. Hitung: jumlah trade closed, win rate, avg R, total R, profit factor,
   max drawdown, posisi masih open/pending. Bandingkan dengan backtest
   varian base (lihat BACKTEST-REPORT.md). Jujur: bila win rate jauh di
   bawah backtest atau avg R <= 0, katakan edge tidak tereplikasi.
   Bandingkan juga singkat dengan metode pertama (MK-Method 15M EMA 21)
   yang diuji paralel di Space yang sama.
3. Laporkan ke chat utama dalam Bahasa Indonesia: ringkasan angka + putusan
   (lanjut / berhenti / ubah aturan) + alasannya. Catat evaluasi ke
   ~/memory/2026-12-01.md dan tambahkan bagian "Forward test 1 minggu"
   ke BACKTEST-REPORT.md.
4. Nonaktifkan cron forward test: cron.update id mk-daily-forward-test
   dengan enabled false, lalu konfirmasi di laporan bahwa cron sudah berhenti.

Aturan keras: rekomendasi + paper ledger saja. TIDAK ada real trading,
TIDAK ada API key, TIDAK ada order, TIDAK ada deposit.
```

## Logika paper ledger (sudah dibangun di daily_scan.py --paper)

- Sinyal baru -> posisi paper status `pending_fill` (entry = close candle sinyal).
- Fill: candle harian berikutnya menyentuh entry (low <= entry) dalam 24 jam
  -> status `open`. Tidak ter-fill dalam 24 jam -> `expired`.
- Close: sentuhan pertama TP (2R) atau SL di candle harian berikutnya
  (bila keduanya dalam satu candle, SL menang — konservatif).
  Tidak kena keduanya dalam 14 hari -> close di harga pasar, catat R.
- Ledger: `paper_ledger.json`; log harian: `paper-log-YYYY-MM-DD.md`;
  statistik berjalan: total posisi, open, pending, closed, win rate,
  total R, avg R.
