# Backtest Report — Brio Trade Advisor (Fase 1)

Per 25 Nov 2026. Script: `backtest_advisor.py`.
Hasil lengkap (ringkasan + per-simbol): `backtest_advisor_results.json`.

## Setup (apel-ke-apel dengan baseline MK-method)

- **Jendela:** 1 Jan – 31 Okt 2025, kline Binance USDT-perpetual 15M
  (data.binance.vision, arsip asli — sama dengan backtest MK-method).
- **Simbol:** 15 yang sama (BTC, ETH, SOL, XRP, DOGE, ADA, LINK, AVAX, LTC,
  DOT, NEAR, ATOM, UNI, ARB, OP).
- **Screening:** IDENTIK dengan `screened_backtest.py` — per hari UTC, hanya
  top-3 gainers (long) / bottom-3 losers (short) + quote volume harian > $5M.
- **Model trade:** IDENTIK dengan `backtest.py` — entry = close candle sinyal
  (kondisi fill limit TIDAK dimodelkan, jadi hasil sedikit optimistis —
  sama untuk semua varian), SL/TP1 dari engine, exit sentuhan pertama
  TP1 (2R) atau SL (SL menang bila sama-sama kena), timeout 48 jam (192
  candle) close di market, satu posisi terbuka per simbol.
- **Mesin sinyal:** MK-method interim (vol 1,5x prev, avoid ON) untuk SEMUA
  varian — yang diuji di sini hanya efek **gate advisor** di atasnya.
- **Satu-satunya perbedaan metodologis dari baseline publikasi:** loop mulai
  di candle ke-250 (bukan ke-21) karena advisor butuh warmup EMA 200 (15M).
  Itu menjelaskan selisih kecil baseline di bawah (3.813 vs 3.845 trade).

## Hasil

| Varian | Trade | Win rate | Avg R | PF | MDD (R) | Total R |
|--------|-------|----------|-------|----|---------|---------|
| baseline MK screened (publikasi) | 3.845 | 38,73% | +0,162 | 1,264 | ~96 | +622 |
| baseline MK screened (direproduksi di sini) | 3.813 | 38,58% | +0,157 | 1,256 | 96,0 | +600,0 |
| **advisor3** — MK + konfluensi ≥ 3/5 + gate HTF 1H/4H + R:R ≥ 1,5 | 1.708 | 38,93% | +0,168 | 1,275 | 33,0 | +287,0 |
| **advisor4** — sama, konfluensi ≥ 4/5 | 1.298 | 39,37% | +0,181 | 1,299 | 38,0 | +235,0 |

(Sinyal engine yang lolos screening: 4.681. Dari situ advisor3 meloloskan
1.708 event dan advisor4 1.298 event — sisanya gugur di konfluensi/gate HTF;
`simulate_events` lalu melewati event yang tumpang tindih dengan posisi terbuka.)

Per-simbol (jumlah trade): lihat `backtest_advisor_results.json`
(`results.<varian>.per_symbol_trades`). Semua 15 simbol menghasilkan trade
di ketiga varian — tidak ada simbol yang nol.

## Interpretasi jujur

1. **Baseline tereproduksi.** 3.813 vs 3.845 trade, avg +0,157R vs +0,162R,
   PF 1,256 vs 1,264 — selisih < 1% dan sepenuhnya dijelaskan oleh warmup
   EMA 200 (mulai i=250). Pipeline backtest advisor sah untuk perbandingan.
2. **Filter advisor TIDAK merusak edge.** Win rate dan avg R per trade naik
   sedikit di kedua varian ketat (advisor3 +0,011R, advisor4 +0,024R vs
   baseline reproduksi). **Tapi kenaikan itu kecil dan belum terbukti
   signifikan:** dengan sebaran outcome R yang didominasi −1/+2 (std ≈ 1,3R),
   standard error rata-rata untuk advisor4 (n=1.298) ≈ 0,036R — selisih
   +0,024R berada di bawah 1 SE. Jangan dibaca sebagai "advisor lebih profit".
3. **Drawdown turun drastis (96R → 33–38R).** Ini efek yang paling nyata.
   Sebagian bersifat mekanis (lebih sedikit trade = lebih sedikit kesempatan
   menumpuk drawdown), tapi bersama avg R yang tidak turun, artinya filter
   membuang banyak trade tanpa membuang edge — kualitas seleksi membaik.
4. **Total R turun** (+600R → +287R / +235R) karena trade jauh lebih sedikit
   (1.708 / 1.298 vs 3.813). Dengan risiko tetap per trade (mis. 0,25%),
   total R adalah yang menentukan pertumbuhan akun — jadi di backtest ini
   **advisor bukan peningkat profit total, melainkan filter kualitas**:
   lebih sedikit trade, edge per trade kurang-lebih sama, drawdown jauh lebih
   kecil. Apakah trade-off itu bagus tergantung toleransi risiko Melatix —
   bukan keputusan yang bisa diambil dari backtest saja.
5. **Aturan 30 trade terpenuhi** (1.708 / 1.298 closed trade) untuk menilai
   backtest ini, TAPI penilaian akhir tetap butuh **forward test paper**
   (Fase 2) — backtest satu rezim (Jan–Okt 2025) tidak membuktikan apa pun
   tentang kondisi pasar 2026.

## Yang TIDAK diklaim

- TIDAK ada klaim "terbukti profit" — belum ada forward test.
- TIDAK ada klaim advisor4 > advisor3 — selisih avg R keduanya (+0,013R)
  juga di dalam noise.
- Angka-angka ini adalah **MK-method + gate advisor**, BUKAN own-method v1
  (v1 belum mendarat saat laporan ini ditulis).

## Langkah berikut (Fase 2 — butuh keputusan Melatix)

1. Daftarkan advisor sebagai metode di Space Uji Metode Trading (tidak dilakukan
   di Fase 1).
2. Pasang cron forward test 15 menit (`python3 advisor.py --paper`, sama
   cadence dengan forward test MK-method), ledger advisor sendiri sudah siap
   (`paper_ledger.json` — 1 posisi open BTW LONG dari run live 05:12 WIB).
3. Evaluasi setelah 30 closed trade (aturan L62): bandingkan win rate / avg R /
   PF / MDD forward test vs backtest ini vs baseline MK forward test.
   Keputusan lanjut/revisi/hentikan dari angka forward test, bukan backtest.
4. Begitu own-method v1 mendarat: swap mesin (lihat README), backtest ulang
   dengan mesin v1, bandingkan dengan angka di laporan ini.
