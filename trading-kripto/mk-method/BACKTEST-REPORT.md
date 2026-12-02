# Backtest Report — Metode Trading Harian mkbijaksana

Per 23 Nov 2026 21:30 WIB. Metode: post @mkbijaksana 2124782600489230734
(screening futures top gainers/losers + volume 24j > $5M; entry close 15M
di atas/bawah EMA 21 + candle solid + volume besar; TP 2–3x risiko;
SL di bawah candle entry atau EMA 21 mana yang lebih dekat; entry limit).

Aturan terkuantifikasi: lihat `mkbijaksana-method-bot-plan.md` §3.3 dan
`mk_rules.py` (body >=60% range, wick <=20%, volume >=1,5x candle
sebelumnya atau > rata-rata 20 candle, avoid: range >2x ATR(14) atau harga
>3% dari EMA 21; SL = max(low candle, EMA21) long / min(high, EMA21) short;
TP1 = 2R, TP2 = 3R).

## Setup

- Data: klines 15M Binance USDT-perpetual ASLI dari arsip publik
  `data.binance.vision` (150 file bulanan, Jan–Okt 2025, 19 MB).
  API Binance diblokir geo dari VM ini — arsipnya tidak.
- Simbol: BTC, ETH, SOL + 12 alt liquid (XRP, DOGE, ADA, LINK, AVAX, LTC,
  DOT, NEAR, ATOM, UNI, ARB, OP). 29.184 candle per simbol.
- Jendela: 1 Jan – 31 Okt 2025. Data crash 20–21 Nov 2026 dikecualikan
  (di luar jendela, sesuai aturan Melatix).
- Model trade: entry di close candle sinyal (penyederhanaan limit order —
  lihat "Keterbatasan"); exit di sentuhan pertama TP1 (2R) atau SL;
  bila keduanya dalam satu candle, SL menang (konservatif); bila tidak kena
  dalam 48 jam (192 candle), close di harga pasar. Satu posisi terbuka per
  simbol. Tanpa slippage, tanpa fee (fee dihitung terpisah di bawah).
- Verifikasi: EMA dicek sama dengan SMA-21 pada candle ke-21 (persis);
  SL/TP sinyal BTC pertama dicek manual dengan tangan (benar).

## Hasil 1 — Aturan entry saja (tanpa screening): TIDAK ADA EDGE

8 varian (volume 1,5x vs rata-rata-20 × avoid on/off × bias HTF 1H on/off):

| Varian | Trade | Win rate | Avg R | Profit factor | Max DD | Total R |
|---|---|---|---|---|---|---|
| vol=mult, avoid=on, htf=off (base) | 15.925 | 33,22% | −0,003 | 0,995 | 272R | −52R |
| vol=mult, avoid=on, htf=on | 10.662 | 33,45% | +0,003 | 1,005 | 207R | +36R |
| vol=mult, avoid=off, htf=off | 16.817 | 33,59% | +0,006 | 1,009 | 261R | +100R |
| vol=mult, avoid=off, htf=on | 11.786 | 33,55% | +0,004 | 1,007 | 239R | +53R |
| vol=avg20, avoid=on, htf=off | 19.573 | 32,50% | −0,025 | 0,963 | 653R | −490R |
| vol=avg20, avoid=on, htf=on | 13.720 | 32,85% | −0,015 | 0,978 | 409R | −199R |
| vol=avg20, avoid=off, htf=off | 20.394 | 33,04% | −0,010 | 0,985 | 497R | −210R |
| vol=avg20, avoid=off, htf=on | 14.870 | 32,99% | −0,012 | 0,983 | 423R | −173R |

Win rate ~33% adalah nilai teoritis jalan acak untuk payoff 2R:1R
(1/(1+2) = 33,3%). Expectancy semua varian ≈ 0 (varian terbaik +0,006R
masih di dalam noise: SE ≈ 0,013R). Filter avoid dan bias HTF tidak
mengubah hasil secara bermakna. Volume 1,5x sedikit lebih baik dari
rata-rata-20. Risiko per trade varian base: rata-rata 0,589% (median
0,526%); rata-rata hold 6,3 candle (1,6 jam).

Setelah fee (varian base): fee 0,02% round-trip → avg −0,18R/trade;
0,04% → −0,37R; 0,05% → −0,46R. Jelas negatif.

## Hasil 2 — Dengan screening Part I (top gainers/losers harian): ADA EDGE

Varian screened: hanya trade simbol yang hari itu masuk top-3 gainers
(long) atau bottom-3 losers (short) dari 15 simbol, volume 24j > $5M.
Aturan entry sama (vol=mult), TP 2R / SL:

| Varian | Trade | Win rate | Avg R | Profit factor | Max DD | Total R |
|---|---|---|---|---|---|---|
| screened, avoid=on | 3.845 | 38,73% | **+0,162** | 1,264 | 96R | +622R |
| screened, avoid=off | 4.373 | 39,79% | **+0,190** | 1,315 | 92R | +829R |

- Signifikansi: +0,162R dengan SE ≈ 0,024R (~7 simpangan baku di atas nol)
  — bukan noise. Perbedaan avoid on/off tidak signifikan; avoid=on dipakai
  karena setia pada post (menghindari candle terlalu besar/terlalu atas).
- Setelah fee (screened avoid=on): 0,02% → **+0,066R**; 0,04% → −0,029R;
  0,05% → −0,077R. Edge hanya bertahan di fee rendah (level maker).
  Varian avoid=off sedikit lebih tahan fee (+0,103R / +0,017R / −0,026R).
- Risiko per trade: rata-rata 0,618% (median 0,566%); hold rata-rata
  6,7 candle (1,7 jam). Max drawdown 96R — pada risiko 1%/trade itu
  setara drawdown modal ~96%; pada 0,25%/trade ~24%. **Sizing harus kecil
  (≤0,25% risiko per trade) agar drawdown bisa ditahan.**
- Distribusi per simbol merata (162–401 trade per simbol) — hasil tidak
  didominasi satu koin.

## Putusan: LANJUT BERSYARAT — hanya varian screened

1. **Screening adalah sumber edge-nya.** Aturan entry saja = lempar koin
   (win 33% = teori jalan acak). Jangan pernah jalankan varian tanpa screening.
2. Edge-nya nyata tapi tipis dan sensitif fee: +0,16R/trade sebelum fee,
   hanya positif di fee ≤ ~0,02–0,03% round-trip. Di fee taker biasa
   (0,04–0,05%) edge-nya habis.
3. Forward test kertas 1–2 minggu memakai konfigurasi screened
   (top gainers/losers + vol > $5M, vol=mult, avoid=on) — itulah yang
   sudah diimplementasikan scanner. Bila forward test tidak mereplikasi
   backtest (win rate jauh di bawah ~38% atau avg R ≤ 0), hentikan.
4. Tidak ada auto trading. Rekomendasi + paper ledger saja.

## Varian SL: low candle / EMA21−ATR buffer / risiko minimum ATR

**Tanggal:** 24 Nov 2026 · **Perintah Melatix (10:25 WIB):** "ya" atas tawaran
backtest varian SL × TP 1,5R. **Latar:** `ANALISIS-SL-REVERSAL.md` membuktikan
SL baseline (max(low candle, EMA21)) terlalu ketat secara sistematis — median
risiko 0,5%, trade SL median hidup 2–3 candle, puncak median berupa wick.
Grid ini menguji apakah SL yang lebih lebar memperbaiki expectancy.

**Metode grid (apel-ke-apel):** konfigurasi screened yang sama persis
(top-3 gainers/losers harian + vol 24j > $5M, vol=mult, avoid=on, jendela
Jan–Okt 2025, 15 simbol, timeout 48 jam, SL menang tie-break, 1 posisi per
simbol). HANYA SL dan TP yang berubah:
SL ∈ {baseline max(low,EMA21), lowonly (low candle saja),
EMA21−0,5×ATR(14), EMA21−1×ATR(14), minrisk-0,5% (risiko =
max(risiko baseline, 0,5% entry))} × TP ∈ {1R, 1,5R, 2R},
untuk metode #1 (EMA21) DAN #2 (MTF-1H-EMA50).
**Cek konsistensi: baseline direproduksi PERSIS** — #1: 3.845 trade, win
38,73%, avg +0,162R, PF 1,264, MDD 96R; #2: 2.424 trade, win 39,23%,
avg +0,177R, PF 1,291, MDD 59R. Grid-nya bisa dipercaya.

### Metode #1 — avg R / trade (PF, MDD R, n trade, win%)

| SL | TP 1R | TP 1,5R | TP 2R |
|---|---|---|---|
| baseline | +0,049 (1,102, 84, 4.139, 52,4%) | +0,115 (1,208, 87,5, 3.962, 44,6%) | +0,162 (1,264, 96, 3.845, 38,7%) |
| lowonly | +0,113 (1,254, 48, 4.012, 55,6%) | +0,170 (1,319, 61,5, 3.791, 46,8%) | +0,218 (1,367, 66, 3.628, 40,6%) |
| EMA21−0,5ATR | +0,159 (1,380, 50, 3.439, 58,0%) | +0,233 (1,460, 70,5, 3.140, 49,4%) | **+0,292 (1,516, 68,7, 2.941, 43,3%)** |
| EMA21−1ATR | +0,198 (1,495, 65,1, 3.088, 59,9%) | +0,274 (1,564, 67, 2.783, 51,1%) | **+0,344 (1,633, 82,2, 2.559, 45,2%)** |
| minrisk-0,5% | +0,110 (1,248, 73,7, 3.996, 55,5%) | +0,169 (1,318, 89,2, 3.783, 46,8%) | +0,208 (1,349, 80,7, 3.640, 40,3%) |

### Metode #2 (MTF-1H-EMA50) — avg R / trade (PF, MDD R, n trade, win%)

| SL | TP 1R | TP 1,5R | TP 2R |
|---|---|---|---|
| baseline | +0,070 (1,151, 44, 2.609, 53,5%) | +0,131 (1,239, 52, 2.491, 45,2%) | +0,177 (1,291, 59, 2.424, 39,2%) |
| lowonly | +0,107 (1,239, 41, 2.568, 55,3%) | +0,161 (1,301, 57,5, 2.431, 46,4%) | +0,200 (1,334, 63, 2.347, 40,0%) |
| EMA21−0,5ATR | +0,150 (1,354, 43, 2.139, 57,5%) | +0,216 (1,423, 54,4, 1.963, 48,7%) | **+0,263 (1,458, 56,8, 1.839, 42,4%)** |
| EMA21−1ATR | +0,195 (1,485, 52, 1.942, 59,7%) | +0,239 (1,478, 61,4, 1.768, 49,7%) | **+0,321 (1,584, 58,2, 1.636, 44,4%)** |
| minrisk-0,5% | +0,098 (1,217, 50, 2.556, 54,9%) | +0,150 (1,278, 61, 2.424, 46,0%) | +0,199 (1,332, 60, 2.341, 40,0%) |

### Apakah perbaikan ini signifikan? YA — bukan noise

- **Paired-diff vs baseline pada trade yang sama (symbol, entry_ts),
  TP 2R:** #1 lowonly +0,054R (z 3,84), EMA21−0,5ATR +0,161R (z 5,99),
  EMA21−1ATR +0,197R (z 6,10), minrisk +0,048R (z 3,60). #2 lowonly
  +0,028R (z 1,98), EMA21−0,5ATR +0,126R (z 3,68), EMA21−1ATR +0,166R
  (z 4,17), minrisk +0,025R (z 1,73, tidak signifikan). Semua varian ATR
  signifikan jauh di atas ambang (z > 3,6, p < 0,001).
- **CI 95% tidak tumpang tindih dengan baseline** untuk varian ATR TP 2R:
  #1 EMA21−1ATR [0,287, 0,402] vs baseline [0,116, 0,208]; #2 EMA21−1ATR
  [0,249, 0,393] vs baseline [0,119, 0,235].
- **Pola monotonik di semua 10 sel** (5 SL × 2 metode): SL lebih lebar ⇒
  avg R lebih tinggi, pada tiap TP. Arah perbaikan kokoh; besaran kombinasi
  terbaik kemungkinan agak optimistis (lihat caveat data-snooping).

### Fee — SL lebar memperbaiki ketahanan fee secara dramatis

Alasannya mekanis: fee dalam R = fee% / risk% — risiko lebih besar ⇒
biaya fee per trade (dalam R) lebih kecil.

| Kombinasi | fee 0,02% | fee 0,04% |
|---|---|---|
| #1 baseline TP 2R | +0,066R | −0,029R |
| #1 EMA21−0,5ATR TP 2R | +0,265R | +0,237R |
| #1 EMA21−1ATR TP 2R | +0,325R | +0,305R |
| #2 baseline TP 2R | +0,107R | +0,037R |
| #2 EMA21−0,5ATR TP 2R | +0,241R | +0,219R |
| #2 EMA21−1ATR TP 2R | +0,305R | +0,289R |

Varian ATR tetap positif nyaman bahkan di fee taker 0,04% — baseline
tidak. Ini perbaikan paling praktis dari grid ini.

### TP 1,5R vs 2R — TP 2R TETAP MENANG

Dalam **10 dari 10 sel** (5 SL × 2 metode), avg R naik monotonik dengan
TP: 1R < 1,5R < 2R. **TP 1,5R TIDAK lebih baik dari 2R pada SL yang
dilonggarkan** — perkiraan kasar di `ANALISIS-SL-REVERSAL.md` (§B.5,
TP 1,5R ~+0,21R) ternyata salah arah: perkiraan itu memakai distribusi
puncak trade SL tanpa memodelkan bahwa SL lebih lebar mengubah trade mana
yang bertahan sampai TP. TP 1R paling buruk di semua sel (dan setelah fee
negatif pada baseline). **Keputusan: TP tetap 2R.**

### Trade-off — win rate naik, tapi loss per trade lebih besar dalam %

- **Win rate naik** karena whipsaw berkurang: #1 38,7% → 43,3% (0,5ATR)
  → 45,2% (1ATR); #2 39,2% → 42,4% → 44,4%.
- **Loss tetap −1R, tapi jarak harga lebih besar:** risiko rata-rata #1
  0,62% → 1,19% (0,5ATR) → 1,51% (1ATR); #2 0,67% → 1,37% → 1,71%.
  Dalam R matematikanya sudah tertangkap — tapi dalam % artinya ukuran
  posisi lebih kecil untuk risiko modal yang sama, dan risiko gap/slippage
  (tidak dimodelkan) lebih besar.
- **Trade lebih sedikit & hold lebih lama:** #1 3.845 → 2.941 (0,5ATR,
  −24%) → 2.559 (1ATR, −33%); hold rata-rata 1,7 jam → 5,7 jam → 8,4 jam.
  Timeout 48 jam muncul (0 trade baseline → 22 di 0,5ATR → 46 di 1ATR).
  Sinyal forward test akan lebih jarang — bukti terkumpul lebih lambat.
- **MDD modal (risiko 0,25%/trade):** #1 baseline 24,0% → lowonly 16,5%
  → 0,5ATR 17,2% → 1ATR 20,5%. #2 baseline 14,8% → 0,5ATR 14,2% →
  1ATR 14,5%. Varian ATR tidak memperburuk MDD modal vs baseline.
- **#1 vs #2 pada SL baru:** tidak ada pemenang jelas — #1 EMA21−1ATR
  +0,344R vs #2 +0,321R (CI tumpang tindih lebar); #2 mempertahankan
  keunggulan MDD (58R vs 82R). Keduanya layak.

### Rekomendasi

1. **Default baru: SL = EMA21 − 0,5×ATR(14) (long) / EMA21 + 0,5×ATR
   (short), TP tetap 2R — untuk KEDUA metode.** Alasan: perbaikan besar
   dan signifikan (+0,292R #1 / +0,263R #2, ~1,8×/1,5× baseline;
   paired z 5,99/3,68), PF 1,516/1,458, MDD-R turun vs baseline,
   tahan fee sampai 0,04%, mempertahankan 76% trade, dan posisinya di
   tengah grid (risiko data-snooping lebih kecil daripada mengambil
   nilai maksimum grid).
2. **Challenger: EMA21 − 1×ATR, TP 2R** (+0,344R #1 / +0,321R #2) —
   avg R tertinggi, tapi ekstrem grid, trade 33% lebih sedikit, MDD-R
   lebih tinggi dari 0,5ATR. Mana yang benar-benar lebih baik diputuskan
   forward test, bukan dengan memilih maksimum backtest.
3. **Fallback paling sederhana: low-only** (+0,218R #1 / +0,200R #2,
   MDD-R terendah 66R/63R, tanpa ATR) — bila buffer ATR dirasa terlalu
   kompleks untuk diimplementasikan di scanner.
4. **JANGAN ubah forward test yang sedang berjalan** (evaluasi 27 Nov
   22:00 WIB) — adopsi SL baru SETELAH evaluasi, supaya perbandingan
   forward test tetap apel-ke-apel. Alternatif: jalankan varian baru
   sebagai paper test paralel — keputusan Melatix.
5. **TP tetap 2R.** TP 1,5R tidak mengalahkan 2R di sel mana pun.

### Caveat (jujur)

- **Data-snooping:** 15 kombinasi per metode diuji pada data yang sama,
  lalu yang terbaik dipilih — angka kombinasi terbaik (+0,344R) hampir
  pasti optimistis di luar sampel. Yang kokoh adalah ARAH (SL lebar
  membantu di semua varian + kedua metode), bukan besaran pastinya.
- Satu rezim pasar (Jan–Okt 2025); belum diuji di rezim lain.
- Entry diasumsikan ter-fill di close (optimistis); tanpa slippage —
  slippage pada SL yang lebih lebar (jarak % lebih besar) belum diukur.
- Paired-diff dihitung pada trade yang cocok di kedua varian; varian ATR
  punya banyak trade baseline yang tidak cocok (962–1.347 trade #1)
  karena hold lebih lama melewatkan sinyal berikutnya (1 posisi/simbol)
  — perbandingan avg R keseluruhan searah dengan paired-diff, jadi
  kesimpulan tidak bergantung pada pasangan yang cocok saja.

### File

- `sl_variants_backtest.py` — script grid (30 kombinasi)
- `backtest_sl_variants_results.json` — metrik lengkap 30 kombinasi +
  trade list baseline #1/#2 dan kombinasi terbaik per metode
  (3,2 MB — trade list lengkap 30 kombinasi tidak disimpan)

## Keterbatasan (jujur)

- Entry diasumsikan ter-fill di close candle sinyal. Post memakai limit
  order yang mungkin tidak ter-fill bila harga tidak kembali — arah bias:
  optimistis (trade yang tidak ter-fill tidak dihitung).
- Tanpa slippage; fee dihitung terpisah, bukan di simulasi.
- Screening di backtest adalah proksi top-3-dari-15 simbol liquid;
  metode aslinya screening seluruh market futures (top gainers sering
  small-cap di luar 15 simbol ini). Scanner live memakai top-15 dari
  ~97 perps OKX — lebih dekat ke metode asli; forward test yang akan
  membuktikan apakah edge-nya bertahan di universe yang lebih luas.
- Periode Jan–Okt 2025 adalah satu rezim pasar; belum diuji di rezim lain.
- Pemilihan varian (avoid on/off) dilakukan setelah melihat hasil —
  bias seleksi ringan; kedua varian screened positif sehingga kesimpulan
  tidak bergantung pada pilihan itu.

## File

- `backtest.py`, `screened_backtest.py`, `mk_rules.py`, `mk_method_scan.py`
- `backtest_results.json` (8 varian), `backtest_trades_base.json`,
  `backtest_screened_avoid_on.json`, `backtest_screened_avoid_off.json`
- `data/klines/` — 150 zip klines Binance UM 15M Jan–Okt 2025
- `verify_backtest.py`, `fee_screened.py` — skrip verifikasi/fee

## Exit berbasis tren: close menembus EMA21 / sinyal berlawanan

Perintah Melatix 24 Nov 14:34 WIB: exit sebaiknya berbasis tren, bukan RR
tetap — kalau harga sudah balik arah, close walau belum mencapai TP 2R.
Kajian backtest offline (tidak menyentuh scanner/cron/ledger/Space).

### Setup (identik dengan grid SL)

- Data, screening, entry, SL-menang-seri, timeout 48 jam: sama persis
  dengan grid SL (Jan–Okt 2025, 15 simbol, screened top-3 + vol > $5M,
  avoid ON). Entry diasumsikan ter-fill di close sinyal (keterbatasan
  yang sama seperti backtest sebelumnya).
- SL tetap aktif sebagai pengaman katastrofe di semua varian. Exit baru
  terjadi pada CLOSE candle (bukan intra-candle); bila SL kena
  intra-candle di candle yang sama, SL menang (konservatif).
- Varian:
  - **A1**: SL 0.5ATR + exit saat close 15M kembali menembus EMA21
    (long: close < EMA21; short: close > EMA21), tanpa TP tetap.
  - **A2**: SL baseline + exit yang sama seperti A1.
  - **B**: SL 0.5ATR + exit saat muncul sinyal entry berlawanan yang
    qualified (aturan entry lengkap, arah berlawanan, simbol sama),
    dievaluasi pada SEMUA candle (bukan hanya yang lolos screening).
  - **Bs** (bonus): seperti B, tapi sinyal berlawanan hanya dihitung
    bila candle itu juga lolos screening hari itu.
  - **C**: SL 0.5ATR + exit mana dulu: close menembus EMA21 ATAU TP 2R.
- Diagnostik tambahan: (a) sentuhan — untuk trade keluar via reversal,
  % yang dalam sisa jendela 48 jam sejak entry kemudian menyentuh +2R
  (upside yang dikorbankan) dan % yang kemudian menyentuh SL (kerugian
  yang dihindari); keduanya bisa terjadi pada trade yang sama.
  (b) **Counterfactual** — untuk tiap trade keluar via reversal, hasil
  seandainya trade itu DITAHAN dengan aturan TP2R + SL yang sama
  (simulate ulang 1 event; SL menang seri, timeout 48 jam). Selisih
  (counterfactual − aktual) negatif = exit reversal menyelamatkan uang;
  positif = exit reversal mengorbankan profit. Ini ukuran bersih yang
  benar karena memperhitungkan urutan sentuhan, bukan sentuhan mentah.
- Ketahanan outlier: median outcome, winsorized mean (clip [-1, +10]R),
  dan pangsa 10 trade terbaik dari total R.

### Step 1 — verifikasi reproduksi (LOLOS PERSIS)

- BASE #1 (SL baseline + TP2R): 3.845 trade, win 38,73%, avg +0,162R,
  PF 1,264, MDD 96,0R — cocok persis dengan laporan.
- SL-0.5ATR TP2R: 2.941 trade, win 43,28%, avg +0,292R, PF 1,516,
  MDD 68,74R — cocok persis dengan laporan.

### Tabel perbandingan (Jan–Okt 2025, screened, 15 simbol)

| Varian | Trade | Win% | Avg R | PF | MDD (R) | Total R | Hold | Fee 0,02% | Fee 0,04% | Median R | Winsor R |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Baseline TP2R | 3.845 | 38,7 | +0,162 | 1,264 | 96,0 | +622 | ~1,7 jam | +0,066 | −0,029 | −1,00 | +0,162 |
| SL-0.5ATR TP2R | 2.941 | 43,3 | +0,292 | 1,516 | 68,7 | +859 | ~4 jam | +0,265 | +0,237 | −1,00 | +0,292 |
| A1: 0.5ATR + EMA21-cross | 3.314 | 35,1 | +0,335 | 1,821 | 103,0 | +1.111 | 3,6 jam | +0,307 | +0,279 | −0,38 | +0,258 |
| A2: baseline SL + EMA21-cross | 3.502 | 28,9 | +0,482 | 1,754 | 161,8 | +1.688 | 3,0 jam | +0,380 | +0,279 | −1,00 | +0,261 |
| B: 0.5ATR + sinyal berlawanan | 2.580 | 34,3 | +0,615 | 2,079 | 128,4 | +1.587 | 8,3 jam | +0,586 | +0,556 | −0,88 | +0,414 |
| Bs: 0.5ATR + sinyal berlawanan (screened) | 2.141 | 25,7 | +0,921 | 2,263 | 122,0 | +1.972 | 15,8 jam | +0,891 | +0,862 | −1,00 | +0,474 |
| C: 0.5ATR + EMA21-cross ATAU TP2R | 3.576 | 37,5 | +0,164 | 1,420 | 71,5 | +586 | 2,4 jam | +0,137 | +0,109 | −0,35 | +0,164 |

Paired-diff vs baseline (trade yang sama, z-score):

| Varian | vs Baseline TP2R | vs SL-0.5ATR TP2R |
|---|---|---|
| A1 | +0,178R (z 4,21) | +0,022R (z 0,49 — TIDAK signifikan) |
| A2 | +0,316R (z 5,25) | +0,145R (z 2,04 — marginal) |
| B | +0,482R (z 6,60) | +0,303R (z 4,21) |
| Bs | +0,765R (z 6,48) | +0,582R (z 5,04) |
| C | +0,012R (z 0,60 — NS) | **−0,141R (z −7,46 — signifikan LEBIH BURUK)** |

10 uji paired-diff dilakukan (5 varian × 2 baseline); ambang koreksi
Bonferroni ≈ z 2,81. Yang lolos: B dan Bs vs kedua baseline; A2 hanya
vs baseline lama, tidak vs SL-0.5ATR.

### Sebaran alasan exit

| Varian | Reversal | TP | SL | Timeout |
|---|---|---|---|---|
| A1 | 2.760 (83,3%) | — | 554 (16,7%) | 0 |
| A2 | 1.490 (42,5%) | — | 2.012 (57,5%) | 0 |
| B | 1.287 (49,9%) | — | 1.271 (49,3%) | 22 (0,9%) |
| Bs | 232 (10,8%) | — | 1.547 (72,3%) | 362 (16,9%) |
| C | 2.125 (59,4%) | 907 (25,4%) | 544 (15,2%) | 0 |

### Diagnostik reversal (Step 3) — counterfactual adalah ukuran bersihnya

| Varian | n reversal | Rata-rata outcome reversal | Kemudian sentuh +2R | Kemudian sentuh SL | Counterfactual (tahan TP2R) − aktual |
|---|---|---|---|---|---|
| A1 | 2.760 | +0,603R | 78,0% (korban rata-rata 1,151R) | 73,7% (hemat rata-rata 1,038R) | **−0,071R** (61,7% menghemat / 38,3% merugikan) |
| A2 | 1.490 | +2,483R | 91,6% (korban −0,722R — exit sudah di atas +2R) | 70,9% (hemat 2,212R) | **−1,088R** (53,9% / 45,9%) |
| B | 1.287 | +1,963R | 79,6% (korban −0,469R) | 57,7% (hemat 1,602R) | **−0,798R** (59,4% / 40,6%) |
| Bs | 232 | +3,299R | 72,0% (korban −2,499R) | 48,7% (hemat 2,220R) | **−1,739R** (57,8% / 42,2%) |
| C | 2.125 | −0,322R | 69,6% (korban 2,313R) | 82,0% (hemat 0,620R) | **+0,234R** (69,4% menghemat / 30,6% merugikan — tapi yang merugikan jauh lebih besar) |

Catatan: persentase sentuhan tidak saling lepas — satu trade bisa
menyentuh +2R DAN SL dalam jendela 48 jam. Counterfactual yang
menyelesaikan urutannya: di A1/A2/B/Bs exit reversal rata-rata
menghemat uang dibanding menahan dengan TP2R; di C exit reversal
rata-rata MERUGIKAN 0,234R per trade.

### Dekomposisi: dari mana datangnya avg R tinggi varian tanpa TP?

Total R = jumlah (outcome × jumlah) per alasan exit:

- A1: reversal 2.760 × +0,603 = +1.664; SL −554 → +1.111.
- A2: reversal 1.490 × +2,483 = +3.700; SL −2.012 → +1.688.
- B: reversal 1.287 × +1,963 = +2.526; SL −1.271; timeout 22 × +15,06 = +331 → +1.587.
- Bs: reversal 232 × +3,299 = +765; SL −1.547; **timeout 362 × +7,606 = +2.753 (140% dari total profit)** → +1.972.
- C: reversal 2.125 × −0,322 = −684; TP 907 × +2 = +1.814; SL −544 → +586.

**Kesimpulan dekomposisi:** edge varian tanpa TP sebagian besar BUKAN
"kerugian yang diselamatkan" oleh exit reversal — melainkan winner
yang TIDAK DI-CAP: trade yang tidak pernah berbalik dibiarkan lari
sampai puluhan R (outlier terbesar: +102,6R, +73,0R, +62,8R — semuanya
dari risiko kecil 0,2–0,6%, jadi gerakan harga moderat menjadi kelipatan
R yang besar). Counterfactual menunjukkan exit reversal sendiri hanya
menghemat 0,07R (A1) sampai 1,74R (Bs) per trade reversal. Di Bs,
aturan exit bahkan hampir tidak bekerja (hanya 10,8% trade keluar via
reversal) — Bs sebenarnya adalah strategi "tahan sampai 48 jam", bukan
uji aturan exit; profitnya didominasi 362 trade timeout.

### Ketahanan terhadap outlier — avg R menipu

- Median outcome NEGATIF di semua varian tanpa TP (A1 −0,38R; A2 −1,00R;
  B −0,88R; Bs −1,00R): trade tipikal KALAH; avg R positif ditopang ekor
  kanan yang gemuk. 10 trade terbaik menyumbang ~25% total R di
  A1/A2/B/Bs (vs 2–3% di baseline TP2R yang ter-cap).
- Winsorized mean (clip [-1, +10]R): A1 +0,258; A2 +0,261; B +0,414;
  Bs +0,474; C +0,164 — vs SL-0.5ATR TP2R +0,292. Setelah dipangkas
  outlier, hanya B dan Bs yang masih di atas SL-0.5ATR TP2R.
- MDD dalam modal (risiko 0,25%/trade): baseline 24,0%; SL-0.5ATR
  17,2%; A1 25,7%; A2 40,4% (terburuk); B 32,1%; Bs 30,5%; C 17,9%.
  Varian tanpa TP punya drawdown ~2× lipat SL-0.5ATR TP2R — profil
  trend-following klasik: win rate rendah, losing streak panjang,
  ditambal winner besar yang jarang.
- Hold jauh lebih lama: B 8,3 jam, Bs 15,8 jam (vs ~4 jam SL-0.5ATR
  TP2R). Forward test 2–3 hari akan menghasilkan sedikit trade
  tertutup untuk B/Bs; evaluasi butuh jendela lebih panjang (5–7 hari)
  atau menilai posisi open juga.

### Rekomendasi

- **C — TOLAK.** Menambah exit EMA21-cross DI ATAS TP2R signifikan
  lebih buruk dari SL-0.5ATR TP2R (−0,141R, z −7,46). Exit reversal
  memotong trade yang kemudian mencapai TP (rata-rata outcome reversal
  −0,322R; 69,6% kemudian menyentuh +2R). Pelajaran: kalau pakai exit
  tren, TP tetap HARUS dilepas — kombinasi keduanya merugikan.
- **A1 — NETRAL, tidak diadopsi.** Tidak berbeda signifikan dari
  SL-0.5ATR TP2R (+0,022R, z 0,49), MDD lebih besar (103R vs 69R),
  win rate lebih rendah (35,1% vs 43,3%). Exit EMA21-cross terlalu
  cepat memicu (83,3% trade keluar via reversal, median −0,20R):
  ia berfungsi sebagai trailing stop yang ketat, bukan penyelamat.
- **A2 — TUNDA.** Lebih baik dari baseline lama (+0,316R, z 5,25)
  tapi hanya marginal vs SL-0.5ATR (+0,145R, z 2,04 — tidak lolos
  koreksi multiple comparison) dan MDD terburuk (161,8R ≈ 40% modal
  pada risiko 0,25%/trade). Edge-nya terkonsentrasi di ekor.
- **B — KANDIDAT FORWARD TEST PARALEL (bila Melatix setuju).**
  SL 0.5ATR + exit sinyal berlawanan (evaluate-only), tanpa TP.
  Kasus terkuat: paired vs SL-0.5ATR +0,303R (z 4,21, lolos
  Bonferroni), PF 2,079, tahan fee (+0,556R pada 0,04%), winsorized
  +0,414R masih di atas SL-0.5ATR. Exit-nya selektif (49,9% trade)
  dan menangkap rata-rata +1,963R. Syarat: forward test paralel
  (baseline tetap jalan), jendela evaluasi 5–7 hari (hold 8,3 jam),
  dan risiko per trade tetap kecil karena MDD backtest 128R.
- **Bs — TUNDA, butuh validasi out-of-sample dulu.** Angka tertinggi
  (+0,921R) tapi paling rapuh: profit didominasi 362 trade timeout
  (+7,606R rata-rata, 140% total profit), aturan exit hanya bekerja
  pada 10,8% trade, win rate 25,7%, hold 15,8 jam. Sebelum forward
  test, uji dulu di periode out-of-sample (mis. data 2024 atau data
  live Nov 2025) untuk memastikan ini bukan artefak satu rezim.
- **Arah ide TERVALIDASI, besaran BELUM.** Premis awal (exit reversal
  menyelamatkan kerugian) benar dalam arti lemah: counterfactual
  negatif di 4 dari 5 varian — exit berbasis tren memang menghemat
  uang dibanding menahan. Tapi kenaikan avg R yang besar datang dari
  winner tanpa cap, bukan dari penyelamatan loser. Dan pemicu yang
  tepat penting: sinyal berlawanan (B) jauh lebih baik daripada
  close menembus EMA21 (A1).

### Caveat (jujur)

- **Data-snooping:** 6 varian exit diuji pada jendela yang sama
  (Jan–Okt 2025); angka terbaik (+0,921R Bs) adalah maksimum dari 6
  dan hampir pasti optimistis out-of-sample. Arah (exit tren membantu;
  tanpa TP winner lari) didukung 4 counterfactual independen + hasil
  trailing 50/200, jadi arahnya kemungkinan nyata, besarannya belum.
- Satu rezim pasar; belum diuji di rezim lain.
- Entry diasumsikan ter-fill di close; tanpa slippage. Slippage
  lebih berbahaya di varian tanpa TP karena exit terjadi di close
  candle reversal (harga sudah bergerak) dan risiko per trade kecil
  (0,2–0,6%) membuat biaya dalam R menjadi besar.
- MDD dihitung dengan konvensi yang sama seperti laporan ini
  (kurva ekuitas diurutkan per trade, dikelompok per simbol) — valid
  untuk perbandingan relatif, nilai absolutnya indikatif.
- Tidak ada klaim profit terbukti: backtest + forward test harus
  membuktikannya; forward test B (bila disetujui) adalah langkah
  berikutnya, bukan adopsi.

### File

- `exit_variants_backtest.py` — script varian exit (impor helper SL +
  metrik dari `sl_variants_backtest.py` agar SL dan metrik identik)
- `backtest_exit_variants_results.json` — metrik lengkap 5 varian +
  baseline + trade list lengkap tiap varian (~7,2 MB)

## Forward test 2–3 hari (24–26 Nov 2026) — evaluasi akhir

**Tanggal evaluasi:** 26 Nov 2026 22:00 WIB. **Ledger final:** run scan terakhir 22:01 WIB (#1/#3/#4) dan 21:46 WIB (#2, cron-nya sudah nonaktif lebih dulu). Dihitung FRESH dari ledger final — bukan dari draft snapshot pagi 26 Nov (`per-coin-ranking-draft-2026-11-26.md` tidak dipakai).

**Cron scan dimatikan:** `mk-method-forward-test`, `mk-sl05atr-forward-test`, `mtf-sl05atr-forward-test` (dinonaktifkan 26 Nov ~22:03–22:05 WIB, terverifikasi `enabled: false`, tidak ada run antre/berjalan); `mtf-forward-test` sudah nonaktif sebelumnya (run terakhir 21:48 WIB). Cron rekap per jam `mk-forward-test-hourly-recap` tetap aktif karena juga melayani own-method v1/v2 (evaluasi 2 Des) — angka MK di sana kini beku pada evaluasi ini.

### Hasil per varian (ukuran utama: AVG R per closed trade)

| Varian | Closed | Win rate | Avg R (±SE, 95% CI) | Total R | PF | MDD | Fee 0,02% | Fee 0,04% | Open | Pending | Expired |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| #1 Baseline (EMA21, SL baseline) | 157 | 39,5% | +0,185 (±0,117, [-0,045, +0,415]) | +29,00 | 1,305 | 16,0R | +0,136 | +0,088 | 3 | 1 | 2 |
| #2 MTF-1H-EMA50 | 120 | 40,8% | +0,225 (±0,135, [-0,040, +0,490]) | +27,00 | 1,38 | 12,0R | +0,183 | +0,141 | 3 | 0 | 2 |
| #3 SL 0.5ATR | 140 | 37,1% | +0,114 (±0,123, [-0,127, +0,355]) | +16,00 | 1,182 | 13,0R | +0,094 | +0,074 | 16 | 1 | 2 |
| #4 MTF + SL 0.5ATR | 101 | 38,6% | +0,158 (±0,146, [-0,128, +0,445]) | +16,00 | 1,258 | 14,0R | +0,140 | +0,122 | 13 | 1 | 2 |

Alasan close (keempat varian): hanya TP1 (+2R) dan SL (−1R). **Tidak ada satu pun close via timeout/expired 48 jam** — semua posisi tertutup kena TP1 atau SL; kolom R timeout di ranking per koin semuanya 0. Total sinyal: #1 163, #2 125, #3 159, #4 117. **35 posisi masih open + 3 pending fill saat cron dimatikan — hasilnya tidak tercatat dan tidak masuk statistik** (paling banyak di #3: 16 open, #4: 13 open, karena SL lebar = hold lebih lama). 8 sinyal expired tanpa fill (GRT long 24 Nov 12:00 dan ONDO short 25 Nov 18:15, di semua varian).

### Perbandingan dengan backtest screened (Jan–Okt 2025, 15 simbol)

| Varian | Backtest: n / WR / avg R / PF / MDD | Forward: n / WR / avg R / PF / MDD | Selisih avg R |
|---|---|---|---|
| #1 Baseline (EMA21, SL baseline) | 3845 / 38,7% / +0,162 / 1,264 / 96R | 157 / 39,5% / +0,185 / 1,305 / 16,0R | +0,023 |
| #2 MTF-1H-EMA50 | 2424 / 39,2% / +0,177 / 1,291 / 59R | 120 / 40,8% / +0,225 / 1,38 / 12,0R | +0,048 |
| #3 SL 0.5ATR | 2941 / 43,3% / +0,292 / 1,516 / 68,7R | 140 / 37,1% / +0,114 / 1,182 / 13,0R | -0,178 |
| #4 MTF + SL 0.5ATR | 1839 / 42,4% / +0,263 / 1,458 / 56,8R | 101 / 38,6% / +0,158 / 1,258 / 14,0R | -0,105 |

**Jujur:** win rate forward test (37,1–40,8%) berada di sekitar backtest screened (~38,7–43,3%) dan avg R positif di keempat varian — kriteria "hentikan bila win rate jauh di bawah ~38% atau avg R ≤ 0" **tidak terpicu**. Tapi bukti ini lemah: n hanya 101–157 closed, SE ~0,12–0,15R, dan **semua interval kepercayaan 95% mencakup 0 sekaligus mencakup angka backtest**. Forward test ini mereplikasi ARAH backtest, bukan membuktikannya — tidak bisa membedakan edge +0,16R dari nol. MDD forward (12–16R) jauh di bawah backtest (59–96R) hanya karena jendela ~2,5 hari dan sedikit trade; bukan bukti MDD lebih kecil. Pada risiko 0,25%/trade, MDD 16R ≈ 4% modal — jangan diekstrapolasi.

### Putusan: BERHENTI (test pertama) + LANJUT ke test baru dengan universe diperbaiki

1. **Test pertama selesai sesuai jadwal; keempat cron scan sudah dimatikan.** Tidak ada adopsi metode sebagai "terbukti" dari test ini.

2. **Keunggulan SL 0,5ATR dari backtest TIDAK tereplikasi.** Backtest: #3 +0,292R vs #1 +0,162R; #4 +0,263R vs #2 +0,177R (ATR jauh lebih baik). Forward: #3 +0,114R vs #1 +0,185R; #4 +0,158R vs #2 +0,225R (ATR lebih BURUK di kedua pasangan). Selisihnya masih dalam noise (SE ~0,12–0,15R), tapi arahnya berlawanan dengan backtest. **Jangan jadikan SL 0,5ATR sebagai default baru dulu** — tetap sebagai penantang di test baru, bukan default.

3. **Peringkat avg R (ukuran utama): #2 MTF +0,225 > #1 +0,185 > #4 +0,158 > #3 +0,114.** Semua selisih antar varian jauh di bawah noise (SE ~0,12–0,15R) — tidak ada varian yang terbukti lebih baik. Total R mentah (#1 +29R, #2 +27R, #3/#4 +16R) TIDAK dipakai untuk verdict karena jumlah closed berbeda; total R keempat ledger juga tidak boleh dijumlahkan (sinyal yang sama muncul di beberapa varian).

4. **LANJUT ke test baru** sesuai keputusan 26 Nov 11:28 WIB (volume USDT wajib). Kajian desain `mtf-4h-study` (27 Nov 08:00 WIB) memutuskan 2 vs 4 varian, filter MTF, dan durasi. Masukan evaluasi ini untuk kajian: (a) perbaiki universe ke volume USDT + top-200 yang benar; (b) dua teratas avg R saat ini #2 dan #1, tapi selisihnya noise — kajian bebas memilih dengan alasan; (c) pertimbangkan penyaring "hanya top-200-USDT" (lihat di bawah: kelompok bukan-top-200 konsisten negatif); (d) TP tetap 2R.

5. Setelah fee, avg R tetap positif di semua varian — 0,02% round-trip: +0,09 s.d. +0,18R; 0,04%: +0,07 s.d. +0,14R (dihitung per trade dari risiko masing-masing: fee dalam R = fee% / risiko%). Catatan: ini paper tanpa slippage; entry diasumsikan ter-fill di close (limit order asli mungkin tidak ter-fill).

### Kelompok volume USDT — edge terkonsentrasi di top-200

Peringkat volume USDT 24j dari OKX `/market/tickers` (USDT-SWAP saja, 542 ticker, diukur 26 Nov ~22:00 WIB): volume USDT = volCcy24h × last, urut menurun, 200 besar = top-200-USDT. **Caveat: peringkat diukur saat evaluasi, bukan saat sinyal** — koin bisa berpindah kelompok selama test; batas rank 200 sangat tipis (rank 200 BONK $1,57M vs rank 201 MINA $1,53M, selisih ~2,6%), jadi penugasan koin di rank ~180–220 rapuh.

| Varian | top-200-USDT: n / WR / avg R / total R / PF | bukan-top-200: n / WR / avg R / total R / PF |
|---|---|---|
| #1 Baseline (EMA21, SL baseline) | 130 / 42,3% / +0,269 / +35,00 / 1,467 | 27 / 25,9% / -0,222 / -6,00 / 0,7 |
| #2 MTF-1H-EMA50 | 105 / 43,8% / +0,314 / +33,00 / 1,559 | 15 / 20,0% / -0,400 / -6,00 / 0,5 |
| #3 SL 0.5ATR | 116 / 38,8% / +0,164 / +19,00 / 1,268 | 24 / 29,2% / -0,125 / -3,00 / 0,824 |
| #4 MTF + SL 0.5ATR | 88 / 40,9% / +0,227 / +20,00 / 1,385 | 13 / 23,1% / -0,308 / -4,00 / 0,6 |

Pola yang sama di keempat varian: kelompok top-200 positif (avg +0,16 s.d. +0,31R, PF 1,27–1,56), kelompok bukan-top-200 negatif (avg −0,13 s.d. −0,40R, PF 0,50–0,82). **Seluruh total R bersih berasal dari top-200** (#1: +35R dari top-200, −6R dari bukan-top-200). Tidak ada koin yang tak ditemukan di ticker saat evaluasi (semua masuk kelompok, tanpa tanda). Koin di dekat batas rank ~180–220 (USDT-SWAP, 26 Nov 22:00 WIB): W 180, BMNR 181, HMSTR 182, XPD 183, CC 184, JCT 185, KAITO 186, XPT 187, SOON 188, SYRUP 189, NVDL 190, DATA 191, PENDLE 192, CFX 193, 0G 194, RENDER 195, HOOD 196, BERA 197, ANIME 198, BOME 199, BONK 200, MINA 201, WDC 202, POL 203, BASED 204, H 205, MRNA 206, CSOPSKHYNIX2L 207, MAGIC 208, CP 209, RAVE 210, SOPH 211, XDP 212, SENT 213, RE 214, ZETA 215, BARD 216, O 217, TRB 218, PYTH 219, CBRS 220. Koin test yang dekat batas: BONK tepat di rank 200, CC 184, CFX 193, POL 203, SENT 213, PYTH 219.

### Caveat universe & sampling (wajib dibaca bersama hasil)

- **BTC/ETH TERKECUALI selama seluruh test pertama: 0 posisi BTC/ETH di keempat ledger.** Penyebab terverifikasi di kode (`mk_method_scan.py` baris 129–137): filter memakai `volCcy24h` (volume base-coin) dibandingkan dengan `VOL_MIN_USD = 5.000.000` — BTC 166.613 BTC/24j dan ETH 4.524.762 ETH/24j (masing-masing ~$7,4 miliar dan ~$5,6 miliar USDT/24j saat evaluasi) lolos dari watchlist karena angkanya sebagai base-coin jauh di bawah 5 juta. Universe forward test ≠ universe backtest (15 simbol liquid termasuk BTC/ETH) — hasil ini tidak boleh disamakan dengan backtest tanpa catatan ini. Perbaikan (volume USDT) berlaku untuk test baru, bukan test ini.

- **Sampling:** run per jam sebelum 24 Nov 12:16 WIB hanya memeriksa candle :45 (25% sampling); sejak 24 Nov 12:16 run tiap 15 menit. Periode sebelum/sesudah perubahan tidak boleh dicampur tanpa catatan.

- **Fill window berubah 24 jam → 1 jam pada 24 Nov 14:31 WIB** (`FILL_WINDOW_HOURS = 1` saat ini). Sinyal yang tidak ter-fill dalam 1 jam menjadi expired (8 sinyal: GRT long 24 Nov 12:00, ONDO short 25 Nov 18:15, di semua varian).

- **Rekonsiliasi Space "Uji Metode Trading":** angka win/loss/total R/PF/MDD Space sama dengan ledger (selisih total R < 0,001R). Space mencatat 1–2 posisi closed tambahan per metode dengan R≈0 dan membiarkan posisi expired-tanpa-fill tetap open (preseden GRT 24 Nov, ONDO di log 26 Nov) — selisih berasal dari cara sinkronisasi Space (posisi dibuka saat sinyal, expired tidak ditutup di Space). Tidak memengaruhi verdict.

- **Varian B (exit sinyal berlawanan, method id 5) bukan bagian evaluasi ini** — evaluasinya terpisah 1 Des 22:00 WIB; cron-nya sudah nonaktif. Angkanya per 26 Nov (16 closed, avg −0,728R) tidak dicampur ke evaluasi #1–#4.

### Ranking per koin/token (dihitung fresh dari ledger final, diurutkan avg R)

Avg dari 1–2 trade tidak sebanding dengan avg dari 10 trade — jumlah closed (n) dicantumkan di tiap baris. R TP1 = jumlah R dari close TP1 (+2R per trade); R timeout = jumlah R dari close expired/timeout (0 di semua varian — tidak ada close timeout). Rank vol = peringkat volume USDT saat evaluasi (542 ticker USDT-SWAP).

#### #1 Baseline (EMA21, SL baseline) — 58 koin, 157 closed

| Koin | n | TP | SL | Total R | Avg R | R TP1 | R timeout | Rank vol |
|---|---|---|---|---|---|---|---|---|
| SEI | 3 | 3 | 0 | +6,00 | +2,000 | +6,00 | +0,00 | 95 |
| ZRO | 3 | 3 | 0 | +6,00 | +2,000 | +6,00 | +0,00 | 86 |
| BONK | 2 | 2 | 0 | +4,00 | +2,000 | +4,00 | +0,00 | 200 |
| FIL | 2 | 2 | 0 | +4,00 | +2,000 | +4,00 | +0,00 | 46 |
| MET | 2 | 2 | 0 | +4,00 | +2,000 | +4,00 | +0,00 | 241 |
| UNI | 2 | 2 | 0 | +4,00 | +2,000 | +4,00 | +0,00 | 28 |
| GRAM | 1 | 1 | 0 | +2,00 | +2,000 | +2,00 | +0,00 | 111 |
| PIEVERSE | 1 | 1 | 0 | +2,00 | +2,000 | +2,00 | +0,00 | 9 |
| SHIB | 1 | 1 | 0 | +2,00 | +2,000 | +2,00 | +0,00 | 91 |
| PUMP | 4 | 3 | 1 | +5,00 | +1,250 | +6,00 | +0,00 | 27 |
| JUP | 6 | 4 | 2 | +6,00 | +1,000 | +8,00 | +0,00 | 112 |
| AERO | 3 | 2 | 1 | +3,00 | +1,000 | +4,00 | +0,00 | 164 |
| CRV | 3 | 2 | 1 | +3,00 | +1,000 | +4,00 | +0,00 | 103 |
| GRASS | 3 | 2 | 1 | +3,00 | +1,000 | +4,00 | +0,00 | 135 |
| HBAR | 3 | 2 | 1 | +3,00 | +1,000 | +4,00 | +0,00 | 121 |
| PEPE | 3 | 2 | 1 | +3,00 | +1,000 | +4,00 | +0,00 | 18 |
| PYTH | 3 | 2 | 1 | +3,00 | +1,000 | +4,00 | +0,00 | 219 |
| ZAMA | 6 | 3 | 3 | +3,00 | +0,500 | +6,00 | +0,00 | 162 |
| BTW | 2 | 1 | 1 | +1,00 | +0,500 | +2,00 | +0,00 | 54 |
| CC | 2 | 1 | 1 | +1,00 | +0,500 | +2,00 | +0,00 | 184 |
| CFX | 2 | 1 | 1 | +1,00 | +0,500 | +2,00 | +0,00 | 193 |
| ENA | 2 | 1 | 1 | +1,00 | +0,500 | +2,00 | +0,00 | 40 |
| FET | 2 | 1 | 1 | +1,00 | +0,500 | +2,00 | +0,00 | 166 |
| IOTA | 2 | 1 | 1 | +1,00 | +0,500 | +2,00 | +0,00 | 361 |
| NEAR | 2 | 1 | 1 | +1,00 | +0,500 | +2,00 | +0,00 | 21 |
| PI | 2 | 1 | 1 | +1,00 | +0,500 | +2,00 | +0,00 | 159 |
| XLM | 2 | 1 | 1 | +1,00 | +0,500 | +2,00 | +0,00 | 90 |
| STRK | 5 | 2 | 3 | +1,00 | +0,200 | +4,00 | +0,00 | 84 |
| APT | 3 | 1 | 2 | +0,00 | +0,000 | +2,00 | +0,00 | 115 |
| ASTER | 3 | 1 | 2 | +0,00 | +0,000 | +2,00 | +0,00 | 118 |
| DGAI | 3 | 1 | 2 | +0,00 | +0,000 | +2,00 | +0,00 | 104 |
| POL | 3 | 1 | 2 | +0,00 | +0,000 | +2,00 | +0,00 | 203 |
| STX | 3 | 1 | 2 | +0,00 | +0,000 | +2,00 | +0,00 | 168 |
| XPL | 3 | 1 | 2 | +0,00 | +0,000 | +2,00 | +0,00 | 77 |
| SKY | 4 | 1 | 3 | -1,00 | -0,250 | +2,00 | +0,00 | 119 |
| STABLE | 4 | 1 | 3 | -1,00 | -0,250 | +2,00 | +0,00 | 416 |
| TIA | 4 | 1 | 3 | -1,00 | -0,250 | +2,00 | +0,00 | 85 |
| TRUMP | 4 | 1 | 3 | -1,00 | -0,250 | +2,00 | +0,00 | 29 |
| VIRTUAL | 4 | 1 | 3 | -1,00 | -0,250 | +2,00 | +0,00 | 171 |
| CAP | 5 | 1 | 4 | -2,00 | -0,400 | +2,00 | +0,00 | 125 |
| NIGHT | 6 | 0 | 6 | -6,00 | -1,000 | +0,00 | +0,00 | 97 |
| ETHFI | 4 | 0 | 4 | -4,00 | -1,000 | +0,00 | +0,00 | 109 |
| KITE | 3 | 0 | 3 | -3,00 | -1,000 | +0,00 | +0,00 | 234 |
| PENGU | 3 | 0 | 3 | -3,00 | -1,000 | +0,00 | +0,00 | 93 |
| TRX | 3 | 0 | 3 | -3,00 | -1,000 | +0,00 | +0,00 | 67 |
| WLFI | 3 | 0 | 3 | -3,00 | -1,000 | +0,00 | +0,00 | 106 |
| ALGO | 2 | 0 | 2 | -2,00 | -1,000 | +0,00 | +0,00 | 138 |
| CRO | 2 | 0 | 2 | -2,00 | -1,000 | +0,00 | +0,00 | 260 |
| GRT | 2 | 0 | 2 | -2,00 | -1,000 | +0,00 | +0,00 | 383 |
| KMNO | 2 | 0 | 2 | -2,00 | -1,000 | +0,00 | +0,00 | 338 |
| SENT | 2 | 0 | 2 | -2,00 | -1,000 | +0,00 | +0,00 | 213 |
| UB | 2 | 0 | 2 | -2,00 | -1,000 | +0,00 | +0,00 | 226 |
| ARB | 1 | 0 | 1 | -1,00 | -1,000 | +0,00 | +0,00 | 68 |
| ATOM | 1 | 0 | 1 | -1,00 | -1,000 | +0,00 | +0,00 | 130 |
| ICP | 1 | 0 | 1 | -1,00 | -1,000 | +0,00 | +0,00 | 101 |
| LIT | 1 | 0 | 1 | -1,00 | -1,000 | +0,00 | +0,00 | 49 |
| ONDO | 1 | 0 | 1 | -1,00 | -1,000 | +0,00 | +0,00 | 82 |
| OP | 1 | 0 | 1 | -1,00 | -1,000 | +0,00 | +0,00 | 108 |

#### #2 MTF-1H-EMA50 — 54 koin, 120 closed

| Koin | n | TP | SL | Total R | Avg R | R TP1 | R timeout | Rank vol |
|---|---|---|---|---|---|---|---|---|
| CRV | 3 | 3 | 0 | +6,00 | +2,000 | +6,00 | +0,00 | 103 |
| ZRO | 3 | 3 | 0 | +6,00 | +2,000 | +6,00 | +0,00 | 86 |
| BONK | 2 | 2 | 0 | +4,00 | +2,000 | +4,00 | +0,00 | 200 |
| SEI | 2 | 2 | 0 | +4,00 | +2,000 | +4,00 | +0,00 | 95 |
| WIF | 2 | 2 | 0 | +4,00 | +2,000 | +4,00 | +0,00 | 102 |
| CC | 1 | 1 | 0 | +2,00 | +2,000 | +2,00 | +0,00 | 184 |
| CFX | 1 | 1 | 0 | +2,00 | +2,000 | +2,00 | +0,00 | 193 |
| FET | 1 | 1 | 0 | +2,00 | +2,000 | +2,00 | +0,00 | 166 |
| FIL | 1 | 1 | 0 | +2,00 | +2,000 | +2,00 | +0,00 | 46 |
| MON | 1 | 1 | 0 | +2,00 | +2,000 | +2,00 | +0,00 | 55 |
| PIEVERSE | 1 | 1 | 0 | +2,00 | +2,000 | +2,00 | +0,00 | 9 |
| UNI | 1 | 1 | 0 | +2,00 | +2,000 | +2,00 | +0,00 | 28 |
| JUP | 5 | 4 | 1 | +7,00 | +1,400 | +8,00 | +0,00 | 112 |
| PUMP | 4 | 3 | 1 | +5,00 | +1,250 | +6,00 | +0,00 | 27 |
| AERO | 3 | 2 | 1 | +3,00 | +1,000 | +4,00 | +0,00 | 164 |
| GRASS | 3 | 2 | 1 | +3,00 | +1,000 | +4,00 | +0,00 | 135 |
| HBAR | 3 | 2 | 1 | +3,00 | +1,000 | +4,00 | +0,00 | 121 |
| PYTH | 3 | 2 | 1 | +3,00 | +1,000 | +4,00 | +0,00 | 219 |
| STRK | 4 | 2 | 2 | +2,00 | +0,500 | +4,00 | +0,00 | 84 |
| BTW | 2 | 1 | 1 | +1,00 | +0,500 | +2,00 | +0,00 | 54 |
| ENA | 2 | 1 | 1 | +1,00 | +0,500 | +2,00 | +0,00 | 40 |
| NEAR | 2 | 1 | 1 | +1,00 | +0,500 | +2,00 | +0,00 | 21 |
| UB | 2 | 1 | 1 | +1,00 | +0,500 | +2,00 | +0,00 | 226 |
| WLFI | 2 | 1 | 1 | +1,00 | +0,500 | +2,00 | +0,00 | 106 |
| XLM | 2 | 1 | 1 | +1,00 | +0,500 | +2,00 | +0,00 | 90 |
| XPL | 2 | 1 | 1 | +1,00 | +0,500 | +2,00 | +0,00 | 77 |
| SKY | 3 | 1 | 2 | +0,00 | +0,000 | +2,00 | +0,00 | 119 |
| TRUMP | 3 | 1 | 2 | +0,00 | +0,000 | +2,00 | +0,00 | 29 |
| VIRTUAL | 3 | 1 | 2 | +0,00 | +0,000 | +2,00 | +0,00 | 171 |
| DGAI | 4 | 1 | 3 | -1,00 | -0,250 | +2,00 | +0,00 | 104 |
| TIA | 4 | 1 | 3 | -1,00 | -0,250 | +2,00 | +0,00 | 85 |
| ZAMA | 5 | 1 | 4 | -2,00 | -0,400 | +2,00 | +0,00 | 162 |
| CAP | 4 | 0 | 4 | -4,00 | -1,000 | +0,00 | +0,00 | 125 |
| ETHFI | 4 | 0 | 4 | -4,00 | -1,000 | +0,00 | +0,00 | 109 |
| NIGHT | 4 | 0 | 4 | -4,00 | -1,000 | +0,00 | +0,00 | 97 |
| TRX | 3 | 0 | 3 | -3,00 | -1,000 | +0,00 | +0,00 | 67 |
| ALGO | 2 | 0 | 2 | -2,00 | -1,000 | +0,00 | +0,00 | 138 |
| GRT | 2 | 0 | 2 | -2,00 | -1,000 | +0,00 | +0,00 | 383 |
| KITE | 2 | 0 | 2 | -2,00 | -1,000 | +0,00 | +0,00 | 234 |
| KMNO | 2 | 0 | 2 | -2,00 | -1,000 | +0,00 | +0,00 | 338 |
| PENGU | 2 | 0 | 2 | -2,00 | -1,000 | +0,00 | +0,00 | 93 |
| SENT | 2 | 0 | 2 | -2,00 | -1,000 | +0,00 | +0,00 | 213 |
| STABLE | 2 | 0 | 2 | -2,00 | -1,000 | +0,00 | +0,00 | 416 |
| APT | 1 | 0 | 1 | -1,00 | -1,000 | +0,00 | +0,00 | 115 |
| ASTER | 1 | 0 | 1 | -1,00 | -1,000 | +0,00 | +0,00 | 118 |
| ATOM | 1 | 0 | 1 | -1,00 | -1,000 | +0,00 | +0,00 | 130 |
| ICP | 1 | 0 | 1 | -1,00 | -1,000 | +0,00 | +0,00 | 101 |
| JTO | 1 | 0 | 1 | -1,00 | -1,000 | +0,00 | +0,00 | 137 |
| LIT | 1 | 0 | 1 | -1,00 | -1,000 | +0,00 | +0,00 | 49 |
| ONDO | 1 | 0 | 1 | -1,00 | -1,000 | +0,00 | +0,00 | 82 |
| OP | 1 | 0 | 1 | -1,00 | -1,000 | +0,00 | +0,00 | 108 |
| PEPE | 1 | 0 | 1 | -1,00 | -1,000 | +0,00 | +0,00 | 18 |
| PI | 1 | 0 | 1 | -1,00 | -1,000 | +0,00 | +0,00 | 159 |
| SUI | 1 | 0 | 1 | -1,00 | -1,000 | +0,00 | +0,00 | 32 |

#### #3 SL 0.5ATR — 60 koin, 140 closed

| Koin | n | TP | SL | Total R | Avg R | R TP1 | R timeout | Rank vol |
|---|---|---|---|---|---|---|---|---|
| JUP | 4 | 4 | 0 | +8,00 | +2,000 | +8,00 | +0,00 | 112 |
| SEI | 3 | 3 | 0 | +6,00 | +2,000 | +6,00 | +0,00 | 95 |
| BTW | 2 | 2 | 0 | +4,00 | +2,000 | +4,00 | +0,00 | 54 |
| ENA | 2 | 2 | 0 | +4,00 | +2,000 | +4,00 | +0,00 | 40 |
| ZRO | 2 | 2 | 0 | +4,00 | +2,000 | +4,00 | +0,00 | 86 |
| CFX | 1 | 1 | 0 | +2,00 | +2,000 | +2,00 | +0,00 | 193 |
| CRO | 1 | 1 | 0 | +2,00 | +2,000 | +2,00 | +0,00 | 260 |
| FLOKI | 1 | 1 | 0 | +2,00 | +2,000 | +2,00 | +0,00 | 286 |
| GRAM | 1 | 1 | 0 | +2,00 | +2,000 | +2,00 | +0,00 | 111 |
| MET | 1 | 1 | 0 | +2,00 | +2,000 | +2,00 | +0,00 | 241 |
| ONDO | 1 | 1 | 0 | +2,00 | +2,000 | +2,00 | +0,00 | 82 |
| PIEVERSE | 1 | 1 | 0 | +2,00 | +2,000 | +2,00 | +0,00 | 9 |
| STRK | 5 | 4 | 1 | +7,00 | +1,400 | +8,00 | +0,00 | 84 |
| AERO | 3 | 2 | 1 | +3,00 | +1,000 | +4,00 | +0,00 | 164 |
| GRASS | 3 | 2 | 1 | +3,00 | +1,000 | +4,00 | +0,00 | 135 |
| PEPE | 3 | 2 | 1 | +3,00 | +1,000 | +4,00 | +0,00 | 18 |
| WLFI | 3 | 2 | 1 | +3,00 | +1,000 | +4,00 | +0,00 | 106 |
| APT | 2 | 1 | 1 | +1,00 | +0,500 | +2,00 | +0,00 | 115 |
| BONK | 2 | 1 | 1 | +1,00 | +0,500 | +2,00 | +0,00 | 200 |
| FIL | 2 | 1 | 1 | +1,00 | +0,500 | +2,00 | +0,00 | 46 |
| HBAR | 2 | 1 | 1 | +1,00 | +0,500 | +2,00 | +0,00 | 121 |
| IOTA | 2 | 1 | 1 | +1,00 | +0,500 | +2,00 | +0,00 | 361 |
| KMNO | 2 | 1 | 1 | +1,00 | +0,500 | +2,00 | +0,00 | 338 |
| PUMP | 2 | 1 | 1 | +1,00 | +0,500 | +2,00 | +0,00 | 27 |
| PYTH | 2 | 1 | 1 | +1,00 | +0,500 | +2,00 | +0,00 | 219 |
| TRUMP | 2 | 1 | 1 | +1,00 | +0,500 | +2,00 | +0,00 | 29 |
| XLM | 2 | 1 | 1 | +1,00 | +0,500 | +2,00 | +0,00 | 90 |
| ASTER | 3 | 1 | 2 | +0,00 | +0,000 | +2,00 | +0,00 | 118 |
| CRV | 3 | 1 | 2 | +0,00 | +0,000 | +2,00 | +0,00 | 103 |
| STABLE | 3 | 1 | 2 | +0,00 | +0,000 | +2,00 | +0,00 | 416 |
| STX | 3 | 1 | 2 | +0,00 | +0,000 | +2,00 | +0,00 | 168 |
| XPL | 3 | 1 | 2 | +0,00 | +0,000 | +2,00 | +0,00 | 77 |
| ETHFI | 4 | 1 | 3 | -1,00 | -0,250 | +2,00 | +0,00 | 109 |
| SKY | 4 | 1 | 3 | -1,00 | -0,250 | +2,00 | +0,00 | 119 |
| TIA | 4 | 1 | 3 | -1,00 | -0,250 | +2,00 | +0,00 | 85 |
| VIRTUAL | 4 | 1 | 3 | -1,00 | -0,250 | +2,00 | +0,00 | 171 |
| CAP | 5 | 1 | 4 | -2,00 | -0,400 | +2,00 | +0,00 | 125 |
| NIGHT | 6 | 0 | 6 | -6,00 | -1,000 | +0,00 | +0,00 | 97 |
| DGAI | 3 | 0 | 3 | -3,00 | -1,000 | +0,00 | +0,00 | 104 |
| KITE | 3 | 0 | 3 | -3,00 | -1,000 | +0,00 | +0,00 | 234 |
| PENGU | 3 | 0 | 3 | -3,00 | -1,000 | +0,00 | +0,00 | 93 |
| PI | 3 | 0 | 3 | -3,00 | -1,000 | +0,00 | +0,00 | 159 |
| POL | 3 | 0 | 3 | -3,00 | -1,000 | +0,00 | +0,00 | 203 |
| UNI | 3 | 0 | 3 | -3,00 | -1,000 | +0,00 | +0,00 | 28 |
| ZAMA | 3 | 0 | 3 | -3,00 | -1,000 | +0,00 | +0,00 | 162 |
| ALGO | 2 | 0 | 2 | -2,00 | -1,000 | +0,00 | +0,00 | 138 |
| GRT | 2 | 0 | 2 | -2,00 | -1,000 | +0,00 | +0,00 | 383 |
| SENT | 2 | 0 | 2 | -2,00 | -1,000 | +0,00 | +0,00 | 213 |
| TRX | 2 | 0 | 2 | -2,00 | -1,000 | +0,00 | +0,00 | 67 |
| UB | 2 | 0 | 2 | -2,00 | -1,000 | +0,00 | +0,00 | 226 |
| ADA | 1 | 0 | 1 | -1,00 | -1,000 | +0,00 | +0,00 | 44 |
| ARB | 1 | 0 | 1 | -1,00 | -1,000 | +0,00 | +0,00 | 68 |
| ATOM | 1 | 0 | 1 | -1,00 | -1,000 | +0,00 | +0,00 | 130 |
| CC | 1 | 0 | 1 | -1,00 | -1,000 | +0,00 | +0,00 | 184 |
| FET | 1 | 0 | 1 | -1,00 | -1,000 | +0,00 | +0,00 | 166 |
| ICP | 1 | 0 | 1 | -1,00 | -1,000 | +0,00 | +0,00 | 101 |
| LIT | 1 | 0 | 1 | -1,00 | -1,000 | +0,00 | +0,00 | 49 |
| NEAR | 1 | 0 | 1 | -1,00 | -1,000 | +0,00 | +0,00 | 21 |
| OP | 1 | 0 | 1 | -1,00 | -1,000 | +0,00 | +0,00 | 108 |
| SHIB | 1 | 0 | 1 | -1,00 | -1,000 | +0,00 | +0,00 | 91 |

#### #4 MTF + SL 0.5ATR — 51 koin, 101 closed

| Koin | n | TP | SL | Total R | Avg R | R TP1 | R timeout | Rank vol |
|---|---|---|---|---|---|---|---|---|
| JUP | 4 | 4 | 0 | +8,00 | +2,000 | +8,00 | +0,00 | 112 |
| SEI | 3 | 3 | 0 | +6,00 | +2,000 | +6,00 | +0,00 | 95 |
| BTW | 2 | 2 | 0 | +4,00 | +2,000 | +4,00 | +0,00 | 54 |
| ENA | 2 | 2 | 0 | +4,00 | +2,000 | +4,00 | +0,00 | 40 |
| ZRO | 2 | 2 | 0 | +4,00 | +2,000 | +4,00 | +0,00 | 86 |
| ASTER | 1 | 1 | 0 | +2,00 | +2,000 | +2,00 | +0,00 | 118 |
| CFX | 1 | 1 | 0 | +2,00 | +2,000 | +2,00 | +0,00 | 193 |
| FIL | 1 | 1 | 0 | +2,00 | +2,000 | +2,00 | +0,00 | 46 |
| MET | 1 | 1 | 0 | +2,00 | +2,000 | +2,00 | +0,00 | 241 |
| ONDO | 1 | 1 | 0 | +2,00 | +2,000 | +2,00 | +0,00 | 82 |
| PIEVERSE | 1 | 1 | 0 | +2,00 | +2,000 | +2,00 | +0,00 | 9 |
| TRUMP | 1 | 1 | 0 | +2,00 | +2,000 | +2,00 | +0,00 | 29 |
| STRK | 4 | 3 | 1 | +5,00 | +1,250 | +6,00 | +0,00 | 84 |
| AERO | 3 | 2 | 1 | +3,00 | +1,000 | +4,00 | +0,00 | 164 |
| GRASS | 3 | 2 | 1 | +3,00 | +1,000 | +4,00 | +0,00 | 135 |
| APT | 2 | 1 | 1 | +1,00 | +0,500 | +2,00 | +0,00 | 115 |
| BONK | 2 | 1 | 1 | +1,00 | +0,500 | +2,00 | +0,00 | 200 |
| HBAR | 2 | 1 | 1 | +1,00 | +0,500 | +2,00 | +0,00 | 121 |
| KMNO | 2 | 1 | 1 | +1,00 | +0,500 | +2,00 | +0,00 | 338 |
| PUMP | 2 | 1 | 1 | +1,00 | +0,500 | +2,00 | +0,00 | 27 |
| PYTH | 2 | 1 | 1 | +1,00 | +0,500 | +2,00 | +0,00 | 219 |
| WLFI | 2 | 1 | 1 | +1,00 | +0,500 | +2,00 | +0,00 | 106 |
| XPL | 2 | 1 | 1 | +1,00 | +0,500 | +2,00 | +0,00 | 77 |
| SKY | 3 | 1 | 2 | +0,00 | +0,000 | +2,00 | +0,00 | 119 |
| VIRTUAL | 3 | 1 | 2 | +0,00 | +0,000 | +2,00 | +0,00 | 171 |
| ETHFI | 4 | 1 | 3 | -1,00 | -0,250 | +2,00 | +0,00 | 109 |
| TIA | 4 | 1 | 3 | -1,00 | -0,250 | +2,00 | +0,00 | 85 |
| CAP | 4 | 0 | 4 | -4,00 | -1,000 | +0,00 | +0,00 | 125 |
| NIGHT | 4 | 0 | 4 | -4,00 | -1,000 | +0,00 | +0,00 | 97 |
| DGAI | 3 | 0 | 3 | -3,00 | -1,000 | +0,00 | +0,00 | 104 |
| PENGU | 3 | 0 | 3 | -3,00 | -1,000 | +0,00 | +0,00 | 93 |
| ALGO | 2 | 0 | 2 | -2,00 | -1,000 | +0,00 | +0,00 | 138 |
| CRV | 2 | 0 | 2 | -2,00 | -1,000 | +0,00 | +0,00 | 103 |
| KITE | 2 | 0 | 2 | -2,00 | -1,000 | +0,00 | +0,00 | 234 |
| SENT | 2 | 0 | 2 | -2,00 | -1,000 | +0,00 | +0,00 | 213 |
| STABLE | 2 | 0 | 2 | -2,00 | -1,000 | +0,00 | +0,00 | 416 |
| TRX | 2 | 0 | 2 | -2,00 | -1,000 | +0,00 | +0,00 | 67 |
| ZAMA | 2 | 0 | 2 | -2,00 | -1,000 | +0,00 | +0,00 | 162 |
| ADA | 1 | 0 | 1 | -1,00 | -1,000 | +0,00 | +0,00 | 44 |
| ATOM | 1 | 0 | 1 | -1,00 | -1,000 | +0,00 | +0,00 | 130 |
| CC | 1 | 0 | 1 | -1,00 | -1,000 | +0,00 | +0,00 | 184 |
| GRT | 1 | 0 | 1 | -1,00 | -1,000 | +0,00 | +0,00 | 383 |
| ICP | 1 | 0 | 1 | -1,00 | -1,000 | +0,00 | +0,00 | 101 |
| LIT | 1 | 0 | 1 | -1,00 | -1,000 | +0,00 | +0,00 | 49 |
| NEAR | 1 | 0 | 1 | -1,00 | -1,000 | +0,00 | +0,00 | 21 |
| OP | 1 | 0 | 1 | -1,00 | -1,000 | +0,00 | +0,00 | 108 |
| PEPE | 1 | 0 | 1 | -1,00 | -1,000 | +0,00 | +0,00 | 18 |
| PI | 1 | 0 | 1 | -1,00 | -1,000 | +0,00 | +0,00 | 159 |
| UB | 1 | 0 | 1 | -1,00 | -1,000 | +0,00 | +0,00 | 226 |
| UNI | 1 | 0 | 1 | -1,00 | -1,000 | +0,00 | +0,00 | 28 |
| XLM | 1 | 0 | 1 | -1,00 | -1,000 | +0,00 | +0,00 | 90 |

### File

- `paper_ledger.json` (4 direktori varian) — ledger final beku 26 Nov 22:01–22:04 WIB
- `~/workspace/goals/trading-kripto-space-and-curriculum/hidden_files/mk_eval_20261126_final.json` — angka lengkap evaluasi ini (per varian + ranking per koin + kelompok volume)
- `~/workspace/goals/trading-kripto-space-and-curriculum/hidden_files/okx_tickers_20261126_2200.json` — snapshot ticker OKX untuk peringkat volume USDT
- `paper-log-2026-11-23.md` s.d. `paper-log-2026-11-26.md` — log harian
