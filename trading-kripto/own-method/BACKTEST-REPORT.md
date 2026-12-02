# Backtest Report — Own-Method v1 "Brio Top-Down Confluence"

Per 25 Nov 2026. Metode: `METHOD-PLAN.md` (v1 murni kurikulum + skill;
tanpa exit R/S/Fibonacci — itu v2; tanpa template MK).
Engine: `own_rules.py` + `backtest.py` (stdlib murni, pola `mk_rules.py`).
**Tidak ada klaim profit — angka apa adanya.**

## 1. Setup

- **Data**: klines Binance USDT-perp ASLI dari `data.binance.vision`
  (arsip bulanan). 15 simbol × 4 interval (1d/4h/1h/15m) × Jan 2024–Okt 2025.
- **Unduhan**: 1.320/1.320 arsip jendela OK, 0 masalah, 57,5 MB
  (`data/download_report.json`). Warmup 2023 (indikator saja, bukan trade):
  223/225 OK — 2 arsip hilang: `ARBUSDT-1d-2023-01` dan `-02` (HTTP 404,
  ARB baru listing ~23 Mar 2023; D1 ARB tetap >200 candle sebelum Jan 2024,
  jadi EMA200 tersedia sejak awal jendela; tanpa dampak).
- **Warmup**: data 2023 dipakai HANYA untuk pemanasan indikator
  (EMA200 D1 butuh 200 candle harian) — tanpa warmup, bias baru tersedia
  Jul 2024 dan IS 2024 tinggal ~5 bulan. Tidak ada trade dari data 2023.
- **Jendela**: entry 1 Jan 2024 – 31 Okt 2025. Walk-forward:
  IS Jan–Des 2024, OOS Jan–Okt 2025 (pemisahan by tanggal entry).
  Crash 20–21 Nov 2026 di luar jendela (aturan Melatix terpenuhi).
- **Model trade** (§3 METHOD-PLAN): entry di close candle konfirmasi 15M;
  TP1 = +2R tutup 50% (+1R terealisasi), sisa SL → breakeven, keluar di
  TP2 (Fib ext 161,8% dari leg H4) / SL-BE / timeout 7 hari;
  SL menang bila TP & SL satu candle (konservatif); setelah TP1, SL-BE
  menang atas TP2 bila satu candle; tanpa TP1/SL dalam 7 hari, seluruh
  posisi ditutup di harga pasar. 1 posisi/simbol, maks 4 paralel,
  kill-switch −2R/hari (WIB) memblokir entry baru. Risiko 0,5%/trade.
- **Keterbatasan yang diketahui** (membuat hasil sedikit optimistis):
  kondisi fill limit-order tidak dimodelkan (entry diasumsikan ter-fill di
  close konfirmasi, sama seperti backtest MK); tanpa slippage; fee
  dihitung terpisah di bawah. `exit_price` di JSON = close candle exit
  (referensi); fill dihitung pada level TP/SL, bukan pada `exit_price`.

## 2. Hasil — IS vs OOS

| Metrik | IS 2024 (n=59) | OOS 2025 (n=47) | Semua (n=106) |
|---|---|---|---|
| Win rate | 37,29% | 29,79% | 33,96% |
| Avg R / trade | +0,129R | **−0,169R** | −0,003R |
| Profit factor | 1,206 | **0,755** | 0,995 |
| Total R | +7,61R (+3,8% modal) | −7,95R (−3,98% modal) | −0,34R (−0,17% modal) |
| Max drawdown | 8,80R (4,40% modal) | 12,86R (6,43% modal) | 13,88R (6,94% modal) |
| Hold rata-rata | 62,3 jam | 52,7 jam | 58,1 jam |
| t-stat mean R (vs 0) | +0,61 (sd 1,615) | −0,86 (sd 1,356) | — |

Fee-adjusted avg R (fee round-trip / R, memakai risk tiap trade):

| Fee | IS | OOS | Semua |
|---|---|---|---|
| 0,02% (mean fee 0,0098R IS / 0,0151R OOS) | +0,119R | **−0,184R** | −0,015R |
| 0,04% (mean fee 0,0196R IS / 0,0301R OOS) | +0,109R | **−0,199R** | −0,027R |

**Bacaan**: IS positif tipis (+0,129R) tapi t-stat 0,61 — tidak berbeda
nyata dari nol (noise). OOS negatif (−0,169R, PF 0,755, t −0,86) dan
setelah fee makin negatif. Pola ini persis peringatan L55/L47 kurikulum:
ranking in-sample ≠ out-of-sample. Total 106 closed trade (>30) sehingga
putusan BOLEH diambil (aturan 30 trade terpenuhi).

## 3. Distribusi per simbol (jumlah trade)

| Simbol | IS | OOS | Semua |
|---|---|---|---|
| BTC | 5 | 6 | 11 |
| ETH | 4 | 2 | 6 |
| SOL | 3 | 7 | 10 |
| XRP | 5 | 4 | 9 |
| DOGE | 4 | 3 | 7 |
| ADA | 3 | 3 | 6 |
| LINK | 6 | 1 | 7 |
| AVAX | 3 | 3 | 6 |
| LTC | 6 | 1 | 7 |
| DOT | 5 | 2 | 7 |
| NEAR | 1 | 2 | 3 |
| ATOM | 0 | 2 | 2 |
| UNI | 3 | 3 | 6 |
| ARB | 5 | 4 | 9 |
| OP | 6 | 4 | 10 |

Tidak ada simbol yang mendominasi; hasil negatif OOS tersebar merata
(bukan satu simbol buruk). ATOM 0 trade di IS — bias/zona tidak pernah
lolos di sana selama 2024.

## 4. Distribusi per alasan exit

| Alasan | IS | OOS | Semua | % semua |
|---|---|---|---|---|
| `sl` (SL penuh −1R) | 37 | 32 | 69 | 65,1% |
| `tp1_tp2` (TP1 lalu TP2) | 10 | 4 | 14 | 13,2% |
| `tp1_sl_be` (TP1 lalu SL-BE, +1R) | 5 | 6 | 11 | 10,4% |
| `tp1_timeout` (TP1 lalu timeout 7 hari) | 3 | 2 | 5 | 4,7% |
| `timeout` (tanpa TP1/SL, tutup pasar) | 4 | 3 | 7 | 6,6% |

TP1 hanya tercapai pada 30/106 trade (28,3%); dari yang mencapai TP1,
14 lanjut ke TP2, 11 kembali ke breakeven, 5 timeout. SL penuh 65,1%
adalah pendorong utama hasil negatif: win rate 34% tidak cukup menutup
rasio karena pemenang rata-rata (+2,50R pada `tp1_tp2`) terlalu jarang.

## 5. Corong sinyal (diagnostik, sanity check)

Dari 64.320 langkah 15M × 15 simbol: zona dibangun 1.051x, zona
disentuh harga 520x, CHoCH lolos 2.090x, gagal reversal 1.767x, gagal
volume 206x → sinyal 107x → 106 closed trade + 1 posisi masih terbuka
di akhir jendela (tidak dihitung). Blokir: skor <3 sebanyak 18.218x
langkah, zona sudah terpakai 3.386x, zona invalid 294x, kadaluarsa TTL
96 jam 316x, risiko ≤0 (entry di bawah SL) 6x, maks paralel 2x,
kill-switch 2x. Funnel ini masuk akal: filter konfluensi + CHoCH +
reversal + volume memang sangat selektif (107 sinyal dari 1.051 zona),
dan urutan kegagalan konsisten (reversal candle adalah filter paling
ketat setelah CHoCH).

## 6. Verifikasi (sebelum laporan ditulis)

- **(a) EMA = SMA-21 pada candle ke-21**: `python3 own_rules.py`
  self-test LULUS — EMA seed sama dengan SMA 21 close pertama
  (selisih < 1e-9), ATR(14) seed = rata-rata 14 TR pertama, fractal-5
  dan hammer terdeteksi benar.
- **(b) Satu sinyal dicek manual dengan tangan** — trade pertama
  (ARB long, entry 1 Jan 2024, skor 4: golden-zone ✓, S/R-flip ✓,
  FVG ✓, round-number ✓, EMA50 ✗):
  leg 1,4315 → 1,669 = 0,2375. Zona: hi = 1,669 − 0,618×0,2375 =
  1,522225 ✓; lo = 1,669 − 0,786×0,2375 = 1,482325 ✓.
  SL = 1,482325 − 0,25×0,0266757 (ATR 1H) = 1,4756561 ✓.
  R = 1,5807 − 1,4756561 = 0,1050439 ✓.
  TP1 = 1,5807 + 2×0,1050439 = 1,7907879 ✓.
  TP2 = 1,5111 (pullback low) + 1,618×0,2375 = 1,895375 ✓.
  Outcome: TP1 lalu TP2 → 1 + 0,5×(1,895375−1,5807)/0,1050439
  = 1 + 0,5×2,9957 = **+2,4978R** ✓ sama dengan JSON.
- **(c) Baseline sanity**: 106 trade, distribusi exit (SL 65% / TP2 13% /
  BE 10% / timeout 11%) masuk akal untuk sistem trend-following selektif;
  tidak ada simbol atau bulan yang mendominasi; 1 posisi terbuka di akhir
  jendela dikeluarkan dari hitungan (bukan dihitung sebagai menang/kalah).

## 7. PUTUSAN: TIDAK LAYAK (dalam bentuk saat ini)

v1 **tidak layak** di-forward-test apa adanya:

1. **OOS gagal**: avg −0,169R, PF 0,755, win rate 29,8% — di bawah
   breakeven bahkan sebelum fee; setelah fee −0,184R s.d. −0,199R.
2. **IS tidak meyakinkan**: +0,129R dengan t-stat 0,61 = noise, bukan
   edge yang terukur. Tidak ada periode yang membuktikan edge.
3. **Struktur kerugian jelas**: 65% trade berakhir SL penuh; hanya 28%
   mencapai TP1. Stop (zona − 0,25×ATR 1H) terlalu sering kena sebelum
   harga bergerak 2R — atau trigger CHoCH+reversal 15M terlalu lemah
   sebagai konfirmasi arah setelah pullback.

**Yang TIDAK disimpulkan**: ini bukan bukti "top-down confluence tidak
bekerja" — ini bukti *parameterisasi v1 ini* tidak bekerja pada
Jan 2024–Okt 2025. Revisi yang layak dikaji (keputusan parent/Melatix,
bukan dikerjakan diam-diam di sini): SL lebih lebar (mis. zona −
0,5×ATR 1H) atau SL berbasis struktur 15M; skor minimum dinaikkan (≥4)
untuk melihat apakah zona skor-4/5 saja punya edge; TP1 1,5R agar lebih
sering tercapai; atau syarat CHoCH diperketat (tunggu retest swing high
yang ditembus). Setiap revisi harus di-backtest ulang walk-forward
(IS/OOS) sebelum forward test — jangan forward-test hasil revisi tanpa
backtest.

**Rekomendasi**: JANGAN daftarkan v1 ke Space Uji Metode Trading untuk
forward test 1 minggu sebelum ada revisi yang lolos backtest OOS.
Scanner (`own_method_scan.py`) tetap disediakan untuk pemakaian
observasi/manual bila parent memutuskan demikian, bukan sebagai
sinyal forward test resmi.

## 9. Addendum — grid revisi & v1.1 (25 Nov 2026, setelah putusan §7)

v1.0 TIDAK didaftarkan untuk forward test. Grid revisi (`grid_runner.py`,
8 kombinasi, kriteria lolos dideklarasikan sebelum melihat hasil:
OOS avg R > 0 DAN PF > 1 DAN n ≥ 30) dijalankan pada data dan jendela
yang sama. Baseline grid mereproduksi v1.0 PERSIS (OOS −0,169R) —
engine tepercaya.

**KOREKSI 25 Nov 2026 — BUG PEMBUKUAN TP1.** Saat backtest v2, ketahuan
`backtest.py` membukukan separuh pertama TP1 sebagai +1,0R (nilai v1.0,
TP1 2R) padahal TP1 v1.1 = 1,5R × 50% = **+0,75R**. Semua trade TP1-hit
kelebihan catat +0,25R. Bug diperbaiki (`TP1_HALF = 0.5 × TP1_R`, 5 tempat
di `backtest.py`) dan grid dijalankan ulang — tabel di bawah ini adalah
hasil grid ulang (pembukuan benar). Baseline v1.0 tidak berubah
(TP1_R=2,0 → TP1_HALF=1,0). Angka v1.1 yang sempat dilaporkan
(IS +0,330R / OOS +0,104R) adalah overstatement dan TIDAK berlaku.

| Kombinasi | IS avg R / PF / n | OOS avg R / PF / n | OOS fee-adj 0,02% / 0,04% |
|---|---|---|---|
| SL 0,25, skor ≥3, TP1 2R (v1.0) | +0,129 / 1,206 / 59 | −0,169 / 0,755 / 47 | −0,184 / −0,199 |
| SL 0,25, skor ≥3, TP1 1,5R | +0,082 / 1,140 / 60 | −0,154 / 0,756 / 50 | — |
| SL 0,25, skor ≥4, TP1 2R | +0,225 / 1,388 / 38 | −0,110 / 0,840 / 30 | — |
| **SL 0,25, skor ≥4, TP1 1,5R (v1.1)** | **+0,219 / 1,415 / 38** | **−0,001 / 0,999 / 31** | **−0,018 / −0,036** |
| SL 0,5, skor ≥3, TP1 2R | +0,003 / 1,004 / 60 | +0,018 / 1,026 / 46 | — |
| SL 0,5, skor ≥3, TP1 1,5R | −0,040 / 0,937 / 60 | −0,222 / 0,665 / 49 | — |
| SL 0,5, skor ≥4, TP1 2R | +0,085 / 1,135 / 38 | −0,167 / 0,764 / 29 | — |
| SL 0,5, skor ≥4, TP1 1,5R | +0,094 / 1,162 / 38 | −0,099 / 0,840 / 30 | — |

(IS avg R baris TP1-1,5R non-v1.1: SL 0,25 skor ≥3 = +0,082; SL 0,5 skor ≥3
= −0,040; SL 0,5 skor ≥4 = +0,094 — dari `grid/grid_results.json` grid ulang.)

**Putusan revisi (terkoreksi): v1.1 = BREAKEVEN, BELUM TERBUKTI.**
OOS −0,001R (PF 0,999, n=31, WR 41,9%, MDD 4,50R), fee-adj negatif.
Tidak ada kombinasi grid yang lolos kriteria secara bermakna (satu-satunya
"lolos" OOS +0,018R dengan IS +0,003R = breakeven di mana-mana, MDD 13,06R;
tidak dipilih — beralih ke sana hanya mengejar noise). v1.1 tetap
didaftarkan ke Space Uji Metode Trading karena forward test 1 minggu yang
sudah berjalan adalah satu-satunya validasi yang tersisa; bila forward
test gagal, hentikan/revisi lagi. Scanner live TIDAK terpengaruh bug
(level TP1 dihitung dari TP1_R dengan benar; bug hanya di akuntansi R
backtest). File: `backtest_results_v1.1.json` (terkoreksi),
`grid/grid_results.json`, `grid/sl0.25_score4_tp1.5/backtest_results.json`.

## 8. File

- `own_rules.py` — engine aturan (EMA/ATR/fractal/bias/skor/CHoCH/level)
- `backtest.py` — walk-forward IS 2024 vs OOS 2025
- `backtest_results.json` — metrik lengkap + 106 trade + diagnostik
- `download_data.py` + `data/download_report.json` + `data/warmup_report.json`
- `own_method_scan.py` — scanner live OKX (lihat `README.md`)
- `README.md` — cara pakai scanner
- Data: `data/klines/` (1.545 zip: 1.320 jendela + 225 warmup)
