# Backtest Report — MK-Method Tandingan: LTF 15M dipandu MTF EMA 50

Per 24 Nov 2026. Perintah Melatix 24 Nov 07:09 WIB. Definisi kuantitatif
penuh: `METHOD-PLAN.md`. **Catatan status (perubahan rencana Melatix
07:11 WIB): backtest ini adalah CATATAN/PEMBANDING, bukan gate —
forward test kertas varian 1H EMA 50 dijalankan langsung.**

## Setup (apples-to-apples dengan dasar)

- Data: klines 15M Binance USDT-perpetual ASLI dari arsip publik
  `data.binance.vision` (150 file bulanan, Jan–Okt 2025) — dibaca dari
  `../mk-method/data/klines/`, tidak diduplikasi.
- Simbol: BTC, ETH, SOL + 12 alt liquid yang sama (XRP, DOGE, ADA, LINK,
  AVAX, LTC, DOT, NEAR, ATOM, UNI, ARB, OP). 29.184 candle per simbol.
- Jendela: 1 Jan – 31 Okt 2025. Data crash 20–21 Nov 2026 dikecualikan
  (di luar jendela, sesuai aturan Melatix).
- Screening (sama): top-3 gainers (long) / bottom-3 losers (short) harian
  dari 15 simbol + volume 24j > $5M.
- Entry 15M (sama): vol=mult 1,5x, avoid=on; entry di close candle sinyal;
  exit sentuhan pertama TP1 (2R) atau SL, SL menang bila seri di satu
  candle; timeout 48 jam (192 candle) close di market; satu posisi
  terbuka per simbol.
- Satu-satunya perbedaan: filter MTF — LONG hanya bila close candle MTF
  terakhir yang sudah close penuh di atas EMA 50 MTF; SHORT hanya bila
  di bawah. Varian A: 1H. Varian B: 4H.
- Verifikasi konsistensi: BASE dihitung-ulang di script yang sama
  (`mtf_backtest.py`) dan hasilnya **persis sama** dengan laporan dasar
  (3.845 trade, win 38,73%, avg +0,162R, PF 1,264, MDD 96R) — jalur
  kode dan data terkonfirmasi identik.

## Hasil

| Varian | Trade | Win rate | Avg R | SE avg R | z vs 0 | PF | Max DD | Total R |
|---|---|---|---|---|---|---|---|---|
| BASE screened (acuan) | 3.845 | 38,73% | **+0,162** | 0,024 | 6,9 | 1,264 | 96R | +622R |
| MTF-1H-EMA50 | 2.424 | 39,23% | **+0,177** | 0,030 | 6,0 | 1,291 | 59R | +429R |
| MTF-4H-EMA50 | 2.063 | 38,63% | **+0,159** | 0,032 | 4,9 | 1,259 | 49R | +328R |

Setelah fee (round-trip, % dari notional):

| Varian | Fee 0,02% → avg R | Fee 0,04% → avg R | Fee 0,05% → avg R | Risiko/trade | Hold rata-rata |
|---|---|---|---|---|---|
| BASE | +0,066R | −0,029R | −0,077R | 0,618% | 1,7 jam |
| MTF-1H-EMA50 | **+0,107R** | **+0,037R** | +0,002R | 0,674% | 1,7 jam |
| MTF-4H-EMA50 | +0,078R | −0,002R | −0,042R | 0,639% | 1,6 jam |

## Analisis jujur

**MTF-1H — perbaikan kecil, TIDAK signifikan secara statistik.**
- Avg R naik +0,015R (0,162 → 0,177). Selisih ini ~0,4 SE dari
  selisih (±0,038R) — tidak signifikan. Win rate nyaris tidak bergerak
  (38,73% → 39,23%).
- Analisis berpasangan: dari 2.424 trade MTF-1H, 2.329 identik dengan
  trade BASE (outcome sama persis — filter hanya membuang trade, tidak
  mengubah outcome trade yang dipertahankan). Filter membuang 1.516
  trade dengan avg +0,136R dan win 37,86% (sedikit di bawah rata-rata
  dasar) — jadi ada seleksi kualitas yang kecil tapi nyata arahnya.
  Gap kept-vs-removed (+0,041R) ≈ 0,9 SE — tetap belum signifikan.
- Yang lebih kokoh: **max drawdown turun 96R → 59R (−39%)** — pada
  risiko 0,25%/trade itu ~15% drawdown modal vs ~24% pada dasar.
  Dan **ketahanan fee membaik**: pada fee 0,04% (level taker) varian
  1H masih +0,037R sementara dasar sudah −0,029R. Sebagian dari
  perbaikan fee ini mekanis (risiko rata-rata per trade lebih besar,
  0,674% vs 0,618%, sehingga biaya fee dalam satuan R lebih kecil —
  terutama karena filter membuang sebagian trade berisiko sangat kecil
  yang biaya fee-nya dalam R sangat besar), bukan murni kualitas sinyal.
- Jumlah trade turun 37% (3.845 → 2.424) — total R ikut turun
  (622R → 429R). Dalam forward test 2–3 hari, jumlah sinyal akan
  lebih sedikit sehingga kesimpulan forward test lebih lambat didapat.

**MTF-4H — tidak ada perbaikan.**
- Avg R 0,159R ≈ dasar (0,162R); win rate sama; trade yang dibuang
  rata-rata +0,166R (persis rata-rata dasar) — filter 4H membuang
  trade acak, bukan trade buruk. Fee 0,04% → −0,002R (impas).
  Satu-satunya perbaikan: max DD 49R (terendah), tapi itu dibeli
  dengan membuang hampir separuh trade tanpa menaikkan kualitas.
  **Varian 4H tidak direkomendasikan.**

## Putusan

- **Varian yang diteruskan ke forward test: MTF-1H-EMA50** — sesuai
  perintah Melatix (forward test jalan langsung, backtest bukan gate).
  Ekspektasi jujur: perbaikan avg R kecil dan belum terbukti signifikan;
  yang paling mungkin terasa di forward test adalah drawdown yang lebih
  dangkal dan ketahanan fee yang lebih baik, bukan win rate yang melonjak.
- **Varian 4H dihentikan** — tidak ada perbaikan vs dasar.
- Kriteria evaluasi forward test (2–3 hari, sama seperti metode #1):
  bandingkan win rate / avg R / total R varian 1H vs metode #1 pada
  jendela yang sama. Bila forward test 1H tidak mereplikasi backtest
  (win rate jauh di bawah ~39% atau avg R ≤ 0), hentikan.

## Varian SL (24 Nov 2026 — ringkas; detail lengkap di metode #1)

Grid SL × TP yang sama (5 SL × 3 TP, screened, Jan–Okt 2025) dijalankan
juga untuk MTF-1H — hasil searah dengan metode #1, baseline direproduksi
persis (2.424 trade, +0,177R, PF 1,291):

| SL (TP 2R) | avg R | PF | MDD R | trade | win% | fee 0,02% / 0,04% |
|---|---|---|---|---|---|---|
| baseline | +0,177R | 1,291 | 59 | 2.424 | 39,2% | +0,107 / +0,037 |
| lowonly | +0,200R | 1,334 | 63 | 2.347 | 40,0% | +0,166 / +0,132 |
| EMA21−0,5ATR | **+0,263R** | 1,458 | 56,8 | 1.839 | 42,4% | +0,241 / +0,219 |
| EMA21−1ATR | **+0,321R** | 1,584 | 58,2 | 1.636 | 44,4% | +0,305 / +0,289 |
| minrisk-0,5% | +0,199R | 1,332 | 60 | 2.341 | 40,0% | +0,169 / +0,139 |

Paired-diff vs baseline (TP 2R): lowonly +0,028R (z 1,98), EMA21−0,5ATR
+0,126R (z 3,68), EMA21−1ATR +0,166R (z 4,17) — varian ATR signifikan.
TP 2R mengalahkan TP 1,5R di semua sel (sama seperti #1). Rekomendasi
sama: default baru **EMA21 − 0,5×ATR, TP 2R**, challenger EMA21 − 1×ATR,
adopsi setelah evaluasi forward test 27 Nov 22:00 WIB. Detail, tabel
lengkap 30 kombinasi, dan caveat data-snooping ada di
`../mk-method/BACKTEST-REPORT.md` ("Varian SL") dan
`../mk-method/backtest_sl_variants_results.json`.

## Keterbatasan (jujur, sama seperti dasar + tambahan)

- Entry diasumsikan ter-fill di close candle sinyal (limit order asli
  mungkin tidak ter-fill) — bias optimistis, sama di semua varian.
- Tanpa slippage; fee dihitung terpisah per trade (fee / risk_pct).
- Screening backtest adalah proksi top-3-dari-15; scanner live memakai
  top-15 dari ~95 perps OKX (lebih dekat ke metode asli).
- Periode Jan–Okt 2025 satu rezim pasar; belum diuji di rezim lain.
- Pemilihan varian 1H vs 4H dilakukan setelah melihat hasil — bias
  seleksi ringan; tapi putusan forward test mengikuti perintah Melatix,
  bukan hasil backtest ini.

## File

- `METHOD-PLAN.md`, `mtf_backtest.py`, `mtf_scan.py`
- `backtest_results.json`, `backtest_base_screened_acuan.json`,
  `backtest_mtf-1h-ema50.json`, `backtest_mtf-4h-ema50.json`
- Data klines dipakai bersama dari `../mk-method/data/klines/`

---

## Forward test (evaluasi akhir — 26 Nov 2026, 22:00 WIB)

**Jendela:** 24 Nov 2026 07:00 WIB → 26 Nov 2026 21:46 WIB (run terakhir
cron, sebelum cron dimatikan). Ledger: `paper_ledger.json` (125 posisi),
log: `paper-log-2026-11-24/25/26.md`. Space Uji Metode Trading,
method id 2 (`mk-mtf-1h-ema50`): angka Space konsisten dengan ledger
(closed 122 di Space vs 120 di ledger — Space menghitung 2 posisi
expired/tak-ter-fill sebagai closed; wins+losses = 120 di keduanya;
total +27,01R, PF 1,380, MDD 12,0R sama).

### Hasil

| Ukuran | MTF-1H-EMA50 forward test |
|---|---|
| Total posisi | 125 (120 closed, 3 open, 2 expired/tak-ter-fill) |
| Win rate | 40,8% (49/120) |
| Avg R | **+0,225R** (SE 0,135; 95% CI −0,040 s.d. +0,490) |
| Total R | +27,00R |
| Profit factor | 1,380 |
| Max drawdown | 12,0R |
| Close | TP1 49 × +2R = +98R; SL 71 × −1R = −71R; expired/timeout 0 |
| Posisi terbuka | ENA long (sinyal 26 Nov 07:00), APT long (21:00), PI short (21:30) |
| 2 posisi expired | GRT long 24 Nov 12:00 (dicoret manual atas perintah Melatix 14:28 WIB — sinyal basi); ONDO short 25 Nov 18:15 (tak ter-fill, kedaluwarsa). Keduanya 0R, tidak masuk statistik closed. |
| Per hari | 24 Nov: 31 closed, −1R, avg −0,032R · 25 Nov: 50 closed, +10R, avg +0,200R · 26 Nov: 39 closed, +18R, avg +0,462R |

### Perbandingan jujur

**(a) vs metode #1 (mkbijaksana-ema21-15m), jendela waktu yang sama
(24 Nov 07:00 – 26 Nov 22:00 WIB, dihitung dari ledger #1):**
#1: 151 closed, win 39,1%, avg **+0,172R**, total +26R, PF 1,283,
MDD 16R. MTF unggul di semua ukuran (avg R +0,053R lebih tinggi,
PF lebih tinggi, MDD lebih dangkal) — **tapi selisih avg R TIDAK
signifikan** (z = 0,29; SE selisih 0,180). Total R nyaris sama
(+27R vs +26R) karena jumlah closed berbeda (120 vs 151);
perbandingan memakai avg R, bukan total R mentah.

**(b) vs backtest screened varian ini (Jan–Okt 2025, 2.424 trade):**
win 39,2%, avg +0,177R, PF 1,291, MDD 59R. Forward test mereplikasi
arah backtest: win 40,8% vs 39,2%, avg +0,225R vs +0,177R
(selisih +0,048R, z = 0,36 — konsisten, bukan kejutan). MDD forward
12R vs 59R backtest **tidak bisa dibandingkan langsung** — 59R
adalah drawdown selama 10 bulan, 12R selama ~3 hari.
Fee: forward test dicatat gross (tanpa fee). Dengan drag fee per
trade dari backtest (−0,070R/trade pada fee 0,02% round-trip;
−0,140R pada 0,04%), estimasi avg R bersih forward test ≈ **+0,155R**
(fee 0,02%) dan ≈ **+0,085R** (fee 0,04%) — tetap positif tapi tipis.
Estimasi ini memakai drag backtest, bukan pengukuran fee live.

**Signifikansi:** avg R forward +0,225R dengan z vs 0 = 1,66 —
interval kepercayaan 95% masih mencakup 0. Dengan n = 120 selama
~3 hari, edge belum terbukti; yang terbukti hanya "tidak menolak
backtest".

### Kelompok volume USDT (perintah Melatix 26 Nov 12:25 WIB)

Peringkat volume USDT 24j dari OKX `/market/tickers` (USDT-SWAP,
542 ticker) saat evaluasi 26 Nov ~22:00 WIB; vol USDT =
volCcy24h × last. 200 besar = top-200-USDT.

| Kelompok | Closed | Win rate | Avg R | Total R | PF |
|---|---|---|---|---|---|
| top-200-USDT | 105 | 43,8% | **+0,314R** | +33R | 1,559 |
| bukan-top-200-USDT | 15 | 20,0% | **−0,400R** | −6R | 0,500 |

**Edge terkonsentrasi di top-200-USDT** — kelompok bukan-top-200
negatif di semua ukuran (n kecil, 15 trade, tapi searah).
Semua koin ledger ditemukan di ticker (tidak ada yang masuk
kelompok bukan-top-200 karena tak ditemukan). Koin dekat batas:
CC rank 184 (1 closed), CFX rank 193 (1), BONK rank 200 (2),
PYTH rank 218 (3), SENT rank 219 (2). Caveat: peringkat diukur
saat evaluasi, bukan saat sinyal — koin bisa berpindah kelompok
selama test.

### Caveat universe & sampling (wajib dicatat)

- **Universe forward test ≠ universe backtest.** Keempat scanner MK
  memakai `volCcy24h` (volume base-coin) vs floor $5M — **BTC dan
  ETH TERKECUALI dari watchlist selama SELURUH test pertama**
  (0 posisi BTC/ETH di keempat ledger; terverifikasi di ledger ini).
  Saat evaluasi, BTC rank 1 volume USDT ($7,58 miliar/24j) dan ETH
  rank 2 ($5,75 miliar/24j). Backtest 15 simbol justru mencakup
  BTC (137 trade) dan ETH (100 trade). **Hasil forward test TIDAK
  boleh disamakan dengan backtest tanpa catatan ini.**
- **Sampling:** run per jam sebelum 24 Nov 12:16 hanya memeriksa
  candle :45; run 15-menit mulai 12:16 WIB. **Fill window berubah
  24j → 1j pada 24 Nov 14:31 WIB** — 26 close terjadi sebelum
  perubahan itu, 94 sesudahnya. Periode sebelum/sesudah perubahan
  tidak boleh dicampur tanpa catatan ini.
- Crash 20–21 Nov 2026 dikecualikan dari pembelajaran (di luar
  jendela test).

### Putusan: BERHENTI (test ini) — metode TIDAK ditolak

- **Cron `mtf-forward-test` DINONAKTIFKAN 26 Nov 2026 21:59 WIB**
  (terverifikasi: enabled=false, next run null, last run 21:48 WIB
  sukses). Test 2–3 hari ini selesai; tujuannya tercapai.
- **Metode tidak ditolak dan tidak diadopsi sebagai default baru.**
  Hasil searah backtest dan unggul tipis vs #1 di jendela yang sama,
  tapi dengan n = 120 selisihnya belum signifikan dan CI masih
  mencakup 0. Mengadopsi atas dasar ini akan menjadi keputusan
  berbasis noise.
- **Lanjut hanya sebagai test baru** (keputusan Melatix 26 Nov
  11:28 WIB): universe WAJIB pakai volume USDT; kajian desain test
  baru (cron `mtf-4h-study`, 27 Nov 08:00 WIB) memutuskan varian
  (2 teratas vs semua 4), filter MTF (1H / 4H / keduanya), dan
  durasi (2–3 hari vs sampai 2 Des). Temuan kelompok volume di atas
  (edge di top-200-USDT) mendukung pembatasan universe ke
  top-200-USDT pada test baru.
- **Catatan terbuka:** 3 posisi paper masih terbuka saat cron
  dimatikan (ENA long sejak 07:00 26 Nov — ~15 jam tanpa TP/SL
  kena, masih dalam timeout 48 jam; APT long 21:00; PI short
  21:30). Tidak ada lagi scanner yang menutupnya — perlu dipantau
  manual atau dimasukkan ke test baru. Status method di Space
  masih `active` (tidak diubah dalam evaluasi ini); penonaktifan
  hanya pada cron.

### Ranking per koin/token (dihitung FRESH dari ledger final saat evaluasi, 26 Nov 22:00 WIB — bukan draft pagi)

Per koin: jumlah TP, jumlah SL, total R, AVG R, jumlah closed.
Diurutkan berdasarkan AVG R; avg dari 1–2 trade tidak sebanding
dengan avg dari 10 trade — baca bersama kolom closed.
**Semua R berasal dari TP1 (+2R per win); 0R dari expired/timeout
closes** (tidak ada close expired di antara posisi ter-fill).

| Rank | Koin | Closed | TP | SL | Total R | Avg R |
|---|---|---|---|---|---|---|
| 1 | CRV | 3 | 3 | 0 | +6,00 | +2,000 |
| 1 | ZRO | 3 | 3 | 0 | +6,00 | +2,000 |
| 3 | BONK | 2 | 2 | 0 | +4,00 | +2,000 |
| 3 | SEI | 2 | 2 | 0 | +4,00 | +2,000 |
| 3 | WIF | 2 | 2 | 0 | +4,00 | +2,000 |
| 6 | CFX | 1 | 1 | 0 | +2,00 | +2,000 |
| 6 | PIEVERSE | 1 | 1 | 0 | +2,00 | +2,000 |
| 6 | FIL | 1 | 1 | 0 | +2,00 | +2,000 |
| 6 | UNI | 1 | 1 | 0 | +2,00 | +2,000 |
| 6 | CC | 1 | 1 | 0 | +2,00 | +2,000 |
| 6 | FET | 1 | 1 | 0 | +2,00 | +2,000 |
| 6 | MON | 1 | 1 | 0 | +2,00 | +2,000 |
| 13 | JUP | 5 | 4 | 1 | +7,00 | +1,400 |
| 14 | PUMP | 4 | 3 | 1 | +5,00 | +1,250 |
| 15 | PYTH | 3 | 2 | 1 | +3,00 | +1,000 |
| 15 | AERO | 3 | 2 | 1 | +3,00 | +1,000 |
| 15 | GRASS | 3 | 2 | 1 | +3,00 | +1,000 |
| 15 | HBAR | 3 | 2 | 1 | +3,00 | +1,000 |
| 19 | STRK | 4 | 2 | 2 | +2,00 | +0,500 |
| 20 | NEAR | 2 | 1 | 1 | +1,00 | +0,500 |
| 20 | UB | 2 | 1 | 1 | +1,00 | +0,500 |
| 20 | ENA | 2 | 1 | 1 | +1,00 | +0,500 |
| 20 | BTW | 2 | 1 | 1 | +1,00 | +0,500 |
| 20 | XLM | 2 | 1 | 1 | +1,00 | +0,500 |
| 20 | WLFI | 2 | 1 | 1 | +1,00 | +0,500 |
| 20 | XPL | 2 | 1 | 1 | +1,00 | +0,500 |
| 27 | TRUMP | 3 | 1 | 2 | 0,00 | 0,000 |
| 27 | SKY | 3 | 1 | 2 | 0,00 | 0,000 |
| 27 | VIRTUAL | 3 | 1 | 2 | 0,00 | 0,000 |
| 30 | DGAI | 4 | 1 | 3 | −1,00 | −0,250 |
| 30 | TIA | 4 | 1 | 3 | −1,00 | −0,250 |
| 32 | ZAMA | 5 | 1 | 4 | −2,00 | −0,400 |
| 33 | CAP | 4 | 0 | 4 | −4,00 | −1,000 |
| 33 | ETHFI | 4 | 0 | 4 | −4,00 | −1,000 |
| 33 | NIGHT | 4 | 0 | 4 | −4,00 | −1,000 |
| 36 | TRX | 3 | 0 | 3 | −3,00 | −1,000 |
| 37 | GRT | 2 | 0 | 2 | −2,00 | −1,000 |
| 37 | STABLE | 2 | 0 | 2 | −2,00 | −1,000 |
| 37 | SENT | 2 | 0 | 2 | −2,00 | −1,000 |
| 37 | KITE | 2 | 0 | 2 | −2,00 | −1,000 |
| 37 | ALGO | 2 | 0 | 2 | −2,00 | −1,000 |
| 37 | PENGU | 2 | 0 | 2 | −2,00 | −1,000 |
| 37 | KMNO | 2 | 0 | 2 | −2,00 | −1,000 |
| 44 | PEPE | 1 | 0 | 1 | −1,00 | −1,000 |
| 44 | ICP | 1 | 0 | 1 | −1,00 | −1,000 |
| 44 | ATOM | 1 | 0 | 1 | −1,00 | −1,000 |
| 44 | ASTER | 1 | 0 | 1 | −1,00 | −1,000 |
| 44 | LIT | 1 | 0 | 1 | −1,00 | −1,000 |
| 44 | ONDO | 1 | 0 | 1 | −1,00 | −1,000 |
| 44 | PI | 1 | 0 | 1 | −1,00 | −1,000 |
| 44 | APT | 1 | 0 | 1 | −1,00 | −1,000 |
| 44 | JTO | 1 | 0 | 1 | −1,00 | −1,000 |
| 44 | SUI | 1 | 0 | 1 | −1,00 | −1,000 |
| 44 | OP | 1 | 0 | 1 | −1,00 | −1,000 |

Total: 54 koin, 120 closed. Peringkat teratas (avg +2,000R) semuanya
n ≤ 3 — tidak bisa dibaca sebagai "koin terbaik", hanya "koin yang
kebetulan menang sedikit". Koin dengan n ≥ 4 dan avg positif hanya
JUP (+1,400R, n=5) dan PUMP (+1,250R, n=4). Di ujung bawah, CAP /
ETHFI / NIGHT (0 TP dari 4) dan TRX (0 dari 3) paling konsisten
merugi — tapi n masih kecil untuk menyimpulkan larangan koin.

