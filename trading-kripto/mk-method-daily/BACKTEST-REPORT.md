# Backtest Report — Metode Harian mkbijaksana #2 (Daily Bullish Engulfing, Spot)

Per 23 Nov 2026 ~22:25 WIB — **REVISI 1Dutc** (menggantikan laporan 22:05 WIB).
Metode: post @mkbijaksana 2118663473454289118 ("Tips trading buat karyawan #1":
spot, long only, daily bullish engulfing, SL di bawah low candle, close saat
cuan 2x risiko, maks 2 posisi). Aturan terkuantifikasi: lihat `METHOD-PLAN.md`
§3.3 dan `daily_rules.py`.

## KOREKSI BUG BATAS HARI — laporan lama (22:05 WIB) TIDAK BERLAKU

Laporan sebelumnya memakai candle OKX `bar=1D`, yang ternyata sejajar
00:00 UTC+8 (buka 16:00 UTC = 23:00 WIB) — BUKAN batas harian metode
(00:00 UTC = 07:00 WIB). Semua angka laporan lama **dicabut**:
base +0,070R (t=+0,71) → **−0,025R**; TP 3R +0,236R (t=+1,79) → **−0,105R**.
"Edge tipis" di laporan lama adalah **artefak batas hari yang salah**.
Scanner diperbaiki ke `bar=1Dutc` (terverifikasi live: candle buka 00:00 UTC
= 07:00 WIB) dan backtest diulang penuh pada data `1Dutc`. Sinyal scan live
pertama (23 Nov 22:01 WIB: FIL, FLOKI) dihitung pada hari HKT — INVALID,
tidak masuk paper ledger. Scan ulang 23 Nov 22:15 WIB (1Dutc): sinyal baru
**WLD** (entry 0,2373, SL 0,2235, TP 0,2649) dan **JTO** (entry 0,2339,
SL 0,2161, TP 0,2695); FIL terverifikasi BUKAN engulfing strict pada hari
UTC yang benar (close 22 Nov 0,532 < open sebelumnya 0,5361).

## Setup

- Data: klines 1Dutc **OKX spot** ASLI via `/api/v5/market/history-candles`
  (sumber sama dengan scanner live; instrumen spot sesuai metode).
  15 simbol × 670 candle harian, **1 Jan 2024 – 31 Okt 2025** (22 bulan).
  Simbol: BTC, ETH, SOL, XRP, DOGE, ADA, LINK, AVAX, LTC, DOT, NEAR, ATOM,
  UNI, ARB, OP — semua ter-cover penuh 670 candle. Alignment terverifikasi:
  semua timestamp candle tepat 00:00 UTC (ts % 86400000 == 0).
  Data `1D` lama disimpan di `data/daily/`, data `1Dutc` yang benar di
  `data/daily_utc/`.
- Data crash 20–21 Nov 2026 dikecualikan (di luar jendela, sesuai aturan Melatix).
- Model trade: sinyal pada close candle harian; entry di close candle sinyal
  (penyederhanaan — lihat "Keterbatasan"); exit di sentuhan pertama TP atau SL
  pada candle harian berikutnya (low ≤ SL → −1R; high ≥ TP → +1,5R/+2R/+3R);
  bila keduanya dalam satu candle, SL menang (konservatif); bila tidak kena
  dalam 14 hari, close di harga pasar. Maks 2 posisi terbuka bersamaan (base).
  Tanpa slippage; fee dihitung terpisah di bawah.
- Verifikasi: trade pertama base (ETH) dicek manual dengan tangan — candle
  sebelumnya merah 7 Jan 2024 (O 2240,66 → C 2221,42), candle sinyal hijau
  8 Jan 2024 (O 2221,42 → C 2330,79), open = close sebelumnya persis dan
  close ≥ open sebelumnya (strict engulfing ✓), SL = low candle sinyal
  2166,00 ✓, entry = close 2330,79 ✓, TP 2R = 2660,37 ✓, kena TP hari ke-3
  (11 Jan, high 2688,88) ✓. Sinyal live WLD/JTO 22 Nov 2026 juga dicek manual
  (keduanya strict engulfing pada candle 1Dutc — lihat laporan perbaikan).

## Hasil — 7 varian (1Dutc)

| Varian | Trade | Win rate | Avg R | Profit factor | Max DD | Total R |
|---|---|---|---|---|---|---|
| **base: strict, TP 2R, SL 0, max 2** | 197 | 35,03% | **−0,025** | 0,960 | 31,31R | −4,96R |
| relaxed, TP 2R, SL 0, max 2 | 222 | 32,43% | −0,068 | 0,894 | 37,25R | −15,08R |
| strict, **TP 3R**, SL 0, max 2 | 177 | 27,68% | **−0,105** | 0,848 | 37,95R | −18,60R |
| strict, **TP 1,5R**, SL 0, max 2 | 222 | 41,44% | **+0,0006** | 1,001 | 23,74R | +0,14R |
| strict, TP 2R, **SL buffer 0,5%**, max 2 | 190 | 34,74% | −0,040 | 0,936 | 28,81R | −7,66R |
| strict, TP 2R, SL 0, **tanpa batas posisi** | 662 | 34,59% | −0,001 | 0,998 | 94,89R | −0,90R |
| relaxed, TP 3R, SL 0, max 2 | 195 | 26,15% | −0,090 | 0,870 | 41,70R | −17,50R |

Detail base: 57 TP (+2R), 120 SL (−1R), 20 timeout (hasil parsial −0,84R s.d.
+0,76R); hold rata-rata 4,58 hari; risiko per trade rata-rata 6,12% harga
(SL di bawah low candle engulfing yang besar — tanpa leverage, ukuran posisi
untuk risiko 1% modal ≈ 16% modal per trade). Distribusi per simbol merata
(7–19 trade per simbol) — hasil tidak didominasi satu koin.
Detail TP 1,5R: 82 TP (+1,5R), 123 SL (−1R), 17 timeout (10 positif,
−0,84R s.d. +0,76R); hold rata-rata 3,81 hari; risiko per trade 6,15%.

## Perbandingan TP 1,5R vs 2R vs 3R (strict, SL 0, maks 2)

Arahan Melatix 23 Nov 22:17 WIB: close/TP tidak harus 2R apalagi 3R —
1,5R juga sudah bagus, yang penting terbukti profit. Varian TP 1,5R
ditambahkan atas arahan ini.

| TP | Trade | Win rate | Breakeven WR | Avg R | Std | SE | t-stat | Max DD |
|---|---|---|---|---|---|---|---|---|
| **1,5R** | 222 | **41,44%** | 40,0% | **+0,0006** | 1,185 | 0,080 | **+0,01** | **23,74R** |
| 2R | 197 | 35,03% | 33,3% | −0,0252 | 1,340 | 0,095 | −0,26 | 31,31R |
| 3R | 177 | 27,68% | 25,0% | −0,1051 | 1,521 | 0,114 | −0,92 | 37,95R |

- **Arah intuisi Melatix benar: TP makin kecil makin baik untuk metode ini.**
  Win rate naik lebih cepat dari turunnya payoff — expectancy membaik
  monotonik saat TP diturunkan (3R → 2R → 1,5R). TP 1,5R juga punya max DD
  terendah (23,74R) dan hold tersingkat (3,81 hari).
- **Tapi "terbukti profit" TIDAK tercapai.** TP 1,5R: avg +0,0006R dengan
  t = +0,01 — persis nol (total +0,14R dari 222 trade). Win rate 41,44%
  hanya 1,44 poin di atas breakeven 40%. Setelah fee spot 0,1% round-trip
  → −0,0239R; 0,2% → −0,0484R. Semua varian TP negatif setelah fee.
- Tidak ada varian TP yang signifikan pada level 5% (|t| ≥ ~1,96).
  TP 1,5R adalah yang terbaik dari ketiganya, tetapi "terbaik" di sini
  berarti **impas, bukan profit**.

## Signifikansi (jujur): tidak ada varian yang terbukti profit

| Varian | Avg R | Std | SE | t-stat |
|---|---|---|---|---|
| base (TP 2R) | −0,025 | 1,340 | 0,095 | **−0,26** |
| relaxed TP 2R | −0,068 | 1,319 | 0,089 | −0,77 |
| **TP 3R** | −0,105 | 1,521 | 0,114 | **−0,92** |
| **TP 1,5R** | **+0,0006** | 1,185 | 0,080 | **+0,01** |
| SL buffer 0,5% | −0,040 | 1,330 | 0,096 | −0,42 |
| uncapped | −0,001 | 1,359 | 0,053 | −0,03 |
| relaxed TP 3R | −0,090 | 1,530 | 0,110 | −0,82 |

- **Semua 7 varian avg R ≤ ~0.** Varian dengan data terbanyak (uncapped,
  662 trade) avg −0,0014R, t = −0,03 — secara statistik persis nol.
- Setelah fee spot: semua varian negatif (base 0,1% → −0,049R; 0,2% →
  −0,073R; TP 1,5R 0,1% → −0,024R; 0,2% → −0,048R).
- Batas maks 2 posisi sangat mengikat: base melewatkan **465 sinyal**
  karena slot penuh (dari ~662 sinyal yang tersedia). Tanpa batas, trade
  naik ke 662 tapi max DD membengkak ke 94,89R dengan avg R yang sama
  (−0,001R) — batas 2 posisi menahan drawdown, bukan menaikkan expectancy.

## Putusan: BERHENTI — metode ini tidak terbukti (putusan lama DICABUT)

1. **Putusan "LANJUT BERSYARAT" dari laporan lama dicabut.** Putusan itu
   bersandar pada backtest berbatas hari HKT yang salah. Pada data `1Dutc`
   yang benar, tidak satu pun dari 7 varian yang menunjukkan edge:
   semuanya avg R ≤ ~0, tidak ada yang signifikan, semuanya negatif
   setelah fee. Ini konsisten dengan temuan Day-4 kurikulum Brio:
   30 pola engulfing, hanya 1 mencapai +1,5R (3,3%).
2. **TP 1,5R adalah varian terbaik, tapi hanya impas.** Arahan Melatix
   (TP tidak harus 2R/3R) benar arahnya — expectancy membaik saat TP
   diturunkan — tetapi 1,5R berhenti tepat di nol (+0,0006R, t=+0,01),
   dan negatif setelah fee. Bukan bukti profit.
3. **Forward test 1 minggu (base TP 2R) TIDAK direkomendasikan sebagai
   validasi.** Backtest base negatif (−0,025R) dan 1 minggu hanya memberi
   ~2 sinyal (backtest ~9 trade/bulan) — terlalu sedikit untuk mengubah
   kesimpulan backtest 22 bulan. Konfigurasi forward test tetap base TP 2R
   seperti post (tidak diubah berdasarkan backtest ini); keputusan lanjut /
   tidaknya forward test ada di Melatix setelah perbaikan ini diverifikasi.
   Bila tetap dijalankan, perlakukan sebagai observasi live, bukan validasi.
4. Tidak ada auto trading. Rekomendasi + paper ledger saja.

## Keterbatasan (jujur)

- Entry diasumsikan ter-fill di close candle sinyal. Post memakai buy pagi
  hari (≈ open candle baru ≈ close kemarin) — arah bias: optimistis
  (trade yang tidak ter-fill tidak dihitung; paper ledger live memakai
  tahap pending-fill sehingga lebih realistis).
- Tanpa slippage; fee dihitung terpisah, bukan di simulasi.
- Periode Jan 2024 – Okt 2025 adalah satu rezim pasar; belum diuji di rezim lain.
- Pemilihan varian TP 1,5R dilakukan atas arahan Melatix setelah melihat
  hasil TP 2R/3R — bias seleksi ringan; angka TP 1,5R harus dibaca sebagai
  hipotesis, bukan bukti.
- Sinyal di backtest dievaluasi pada 15 simbol liquid; scanner live memeriksa
  seluruh top-200 (lebih banyak small-cap, bisa lebih volatil).

## File

- `daily_rules.py`, `daily_scan.py`, `backtest.py`, `METHOD-PLAN.md`
- `backtest_results.json`, `backtest_trades_<variant>.json` (7 file)
- `data/daily/` — data 1D lama (SALAH batas hari, disimpan sebagai arsip)
- `data/daily_utc/` — 15 file JSON klines 1Dutc OKX spot Jan 2024 – Okt 2025
- `data/universe.json` — top-200 CoinGecko (cache)
- `runs/` — scan live pertama yang SALAH (20261123-2201: FIL, FLOKI, HKT)
  dan scan ulang yang benar (20261123-2215: WLD, JTO, 1Dutc)
