# METHOD-PLAN — Metode Klasik 50/200 (benchmark)

Per 24 Nov 2026. Perintah Melatix 24 Nov 07:30 WIB: "apa sekalian jalan
sekalian bandingkan dg metode klasik yg pakai ema50 dan ema200 saja?
(sy lupa EMA atau SMA, 50 200)". Melatix sendiri tidak ingat EMA atau
SMA — karena itu diuji KEDUANYA. **Perubahan rencana Melatix 07:34 WIB:
PAKAI BACKTEST SAJA — tidak ada forward test, tidak ada scanner live,
tidak ada cron, tidak ada registrasi Space.** Alasannya: metode daily
hampir pasti 0 sinyal dalam jendela forward test, jadi backtest sudah
cukup sebagai pembanding.

## 1. Metode yang dibandingkan (acuan)

- **Metode #1 MK-Method (screened, avoid=on):** 3.845 trade, win 38,73%,
  avg **+0,162R**, PF 1,264, max DD 96R; fee 0,02% → +0,066R.
  Lihat `../mk-method/BACKTEST-REPORT.md`.
- **Metode tandingan MTF-1H EMA 50:** 2.424 trade, win 39,23%, avg
  **+0,177R**, PF 1,291, max DD 59R; fee 0,02% → +0,107R.
  Lihat `../mk-method-mtf/BACKTEST-REPORT.md`.
- Keduanya: entry 15M, TP 2R / SL, timeout 48 jam, ribuan trade.

## 2. Ide benchmark: golden cross 50/200

Metode klasik yang paling dikenal: beli saat MA50 memotong ke atas MA200
(golden cross), jual saat memotong ke bawah (death cross). Ini benchmark
yang jujur untuk dua pertanyaan: (a) apakah sinyal tren jangka panjang
yang lambat mengalahkan sinyal momentum 15M yang cepat? (b) EMA atau SMA
yang lebih baik untuk cross 50/200?

Hipotesis yang diuji, bukan diasumsikan:
- Golden cross menandai awal tren naik berminggu-minggu — satu trade bisa
  menangkap gerakan besar, tapi sinyalnya jarang (puluhan, bukan ribuan)
  dan telat (cross terjadi setelah sebagian gerakan sudah jalan).
- EMA (responsif) mestinya memberi sinyal lebih awal dari SMA, tapi juga
  lebih banyak whipsaw (cross palsu di pasar sideways).
- Bila avg R tidak lebih baik dari +0,162R dasar dengan signifikansi yang
  bisa dipegang → klasik tidak mengalahkan metode 15M; ia hanya benchmark.

## 3. Aturan terkuantifikasi (penuh)

### 3.1 Timeframe dan arah
- **Daily, LONG-ONLY.** Golden cross memang long-only; tidak ada short.
- Candle daily = klines Binance UM 1d, buka 00:00 UTC (= 07:00 WIB).
  Verifikasi: semua `ts % 86400000 == 0` (lolos assert di download).
  Pelajaran MK-Daily (bar OKX `1D` sejajar UTC+8) tidak berlaku di sini
  karena data Binance memang UTC — tapi alignment tetap diverifikasi,
  bukan diasumsikan.

### 3.2 Cross — hanya pada close candle
- **Golden cross pada hari d:** MA50(d) > MA200(d) DAN MA50(d−1) ≤
  MA200(d−1). **Death cross:** MA50(d) < MA200(d) DAN MA50(d−1) ≥
  MA200(d−1). Cross intra-day diabaikan (tidak ada lookahead/repaint).
- EMA memakai seed SMA (persis `mk_rules.ema`); SMA memakai jendela
  bergeser biasa. MA50 butuh 50 candle, MA200 butuh 200 candle — keduanya
  baru tersedia setelah ~17 Des 2023 (data mulai 1 Jun 2023).

### 3.3 Entry / SL / TP / exit
- Entry: **close candle cross d** (asumsi ter-fill di close — sama
  seperti metode lain, bias optimistis yang sama).
- SL = **low candle cross d** (konvensi sama seperti MK-Daily: SL di bawah
  low candle sinyal). R = entry − SL. Bila low == close (risk 0) → trade
  dilewati (tidak terjadi di jendela ini).
- TP1 = entry + 2R (kerangka risiko yang sama dengan metode lain, supaya
  avg R bisa dibandingkan langsung; juga sesuai prinsip Melatix: TP tidak
  harus 2–3R, yang penting terbukti profit).
- Exit pada hari pertama setelah entry yang memenuhi salah satu, dengan
  urutan: (1) low hari itu ≤ SL → −1R; (2) high hari itu ≥ TP → +2R;
  bila keduanya dalam satu candle, **SL menang** (konservatif, sama
  seperti metode lain); (3) death cross pada close hari itu → close di
  harga close hari itu, outcome = (close − entry)/R; (4) timeout 90 hari
  → close di harga pasar. Satu posisi terbuka per simbol.
- Alasan timeout 90 hari: golden-cross trade yang belum TP/SL dalam 3
  bulan sudah bukan tren yang diharapkan lagi; tanpa timeout, satu posisi
  bisa menggantung melewati seluruh jendela (dan menghalangi sinyal
  berikutnya). 90 hari ≈ 3× hold rata-rata yang diharapkan dari trade tren.

### 3.4 Sizing (rekomendasi)
Risiko rata-rata per trade metode ini besar (EMA 6,82%, SMA 4,19% —
  vs 0,62% pada metode 15M), karena SL = low candle daily yang lebar.
  Pada risiko 1% modal per trade, ukuran posisi ≈ 15% modal (EMA).
  Max DD dalam R kecil (5–11R), tapi itu dalam satuan R — selalu hitung
  drawdown modal = max DD × risiko/trade.

## 4. Yang diuji (2 varian)

| Varian | MA | Entry | SL / TP / exit |
|---|---|---|---|
| EMA 50/200 | EMA 50 vs EMA 200 | close hari golden cross | SL low candle sinyal / TP 2R / death-cross close / timeout 90 hari |
| SMA 50/200 | SMA 50 vs SMA 200 | sama | sama |

Metrik per varian: jumlah trade, win rate, avg R, SE, z vs 0, CI 95%,
profit factor, total R, max DD, avg R setelah fee 0,02% dan 0,1%
round-trip, risiko rata-rata per trade (%), hold rata-rata (hari),
alasan close (TP/SL/death-cross/timeout).

## 5. Kriteria keputusan

- **Benchmark menang** bila avg R setelah fee jelas lebih tinggi dari
  dasar (+0,162R) DAN selisihnya signifikan secara statistik.
- Dengan n ≈ 30, SE ≈ 0,25R — selisih harus > ~0,5R untuk signifikan.
  Ekspektasi jujur sebelum melihat hasil: hampir pasti TIDAK signifikan.
  Yang bisa diputuskan dari sampel sekecil ini hanyalah arah dan
  besaran kasar, bukan keunggulan yang terbukti.
- **EMA vs SMA:** varian dengan avg R lebih tinggi + PF lebih baik
  adalah "pemenang" untuk benchmark, dengan catatan signifikansi yang sama.

## 6. Arsitektur (backtest saja)

- `download_data.py` — unduh klines Binance UM 1d bulanan Jun 2023–Okt
  2025 (435 zip) dari data.binance.vision → `data/<SYM>.json`
  (13.260 candle, 884/simbol, alignment UTC terverifikasi).
- `classic_rules.py` — sma/ema (seed SMA), deteksi cross pada close,
  compute_levels (entry/SL/TP).
- `classic_backtest.py` — simulasi kronologis kedua varian + metrik +
  fee-adjusted avg R. Jendela evaluasi 1 Jan 2024–31 Okt 2025 (warmup
  Jun–Des 2023 untuk MA200).
- `BACKTEST-REPORT.md` — hasil + putusan jujur.
- TIDAK ADA: scanner live, paper ledger, cron, registrasi Space
  (perubahan rencana Melatix 07:34 WIB — backtest saja).

## 7. Aturan keras

- Paper/backtest saja. Tanpa API key, tanpa order, tanpa deposit.
- Data crash 20–21 Nov 2026 dikecualikan (di luar jendela backtest).
- Jangan klaim edge dari sampel kecil. Laporkan CI dan SE apa adanya.
