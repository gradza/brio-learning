# METHOD-PLAN — MK-Method Tandingan: LTF 15M dipandu MTF EMA 50

Per 24 Nov 2026. Perintah Melatix 24 Nov 07:09 WIB: "yang sekarang kan hanya
pakai EMA21 ya? coba modif sedikit bikin method tandingan dgn masukkan EMA50
misalnya. intinya LTF yg diguide MTF."

## 1. Metode dasar yang ditandingi (acuan)

MK-Method (metode #1, post @mkbijaksana 2124782600489230734) — lihat
`../mk-method/BACKTEST-REPORT.md` dan `../mkbijaksana-method-bot-plan.md` §3.3.
Varian acuan (satu-satunya yang punya edge terukur): **screened, avoid=on**:
screening top-3 gainers (long) / bottom-3 losers (short) harian + vol 24j
> $5M; entry close 15M di atas/bawah EMA 21 + body ≥60% + wick ≤20% +
volume ≥1,5x candle sebelumnya + avoid-filter ON; SL = low candle entry atau
EMA 21 mana yang lebih dekat; TP1 2R; timeout 48 jam. Backtest Jan–Okt 2025,
15 simbol: **3.845 trade, win 38,73%, avg +0,162R, PF 1,264, max DD ~96R**;
setelah fee 0,02% round-trip → +0,066R; 0,04% → −0,029R.

## 2. Ide tandingan: LTF diguide MTF

Kelemahan yang diserang: sinyal 15M EMA 21 diambil **tanpa peduli arah tren
yang lebih besar**. Di pasar yang sedang tren turun kuat, long 15M di atas
EMA 21 sering hanya pantulan (dead-cat bounce) yang gagal mencapai TP 2R;
sebaliknya short 15M di tren naik kuat sering hanya koreksi dangkal.
Screening top gainers/losers sudah memilih arah momentum harian, tapi
momentum harian bisa berbalik dalam hitungan jam — filter MTF menambahkan
lapisan kedua: **hanya ambil sinyal yang searah dengan tren timeframe yang
lebih tinggi (MTF)**.

Hipotesis (diuji, bukan diasumsikan):
- Filter MTF memangkas sinyal melawan tren → jumlah trade turun,
  win rate naik, expectancy (avg R) naik.
- Harga yang dibayar: sebagian trade bagus ikut terbuang (sinyal awal
  pembalikan tren ditolak karena MTF belum berbalik), dan di pasar
  sideways/ranging filter ini bisa membuang trade tanpa menambah kualitas.
- Bila avg R tidak naik (atau malah turun) → hipotesis ditolak, metode
  tandingan tidak dilanjutkan. Backtest yang memutuskan, bukan intuisi.

## 3. Aturan terkuantifikasi (penuh)

Aturan entry 15M **identik** dengan metode dasar (vol=mult, avoid=on).
Satu-satunya tambahan adalah filter MTF di bawah. Semua ambang lain
tidak diubah supaya perbandingan apples-to-apples.

### 3.1 Screening (sama persis dengan dasar)
1. Universe 15 simbol yang sama (BTC, ETH, SOL, XRP, DOGE, ADA, LINK, AVAX,
   LTC, DOT, NEAR, ATOM, UNI, ARB, OP).
2. Per hari (UTC): top-3 gainers → long saja; bottom-3 losers → short saja;
   volume 24j (quote volume) > $5M. Simbol di luar itu tidak di-trade hari itu.

### 3.2 Entry LTF 15M (sama persis dengan dasar)
LONG (short = cerminan):
1. Close candle 15M > EMA 21 (15M).
2. Body candle ≥ 60% dari range candle.
3. Upper wick ≤ 20% dari range candle.
4. Volume candle ≥ 1,5x volume candle sebelumnya.
5. Avoid-filter ON: range candle ≤ 2× ATR(14) 15M DAN harga tidak > 3%
   di atas EMA 21.
6. Entry: limit di harga close candle sinyal (di backtest diasumsikan
   ter-fill di close — sama seperti dasar, bias optimistis yang sama).

### 3.3 Filter MTF — EMA 50 (SATU-SATUNYA PERBEDAAN)
- **Varian A (MTF-1H):** ambil candle 1H terakhir yang sudah close penuh
  pada saat candle sinyal 15M close. LONG hanya bila close 1H itu
  **di atas EMA 50 (1H)**; SHORT hanya bila close 1H itu **di bawah
  EMA 50 (1H)**. EMA 50 dihitung dari close 1H (seed SMA-50, sama seperti
  fungsi `ema()` di `mk_rules.py`).
- **Varian B (MTF-4H):** sama, tapi timeframe 4H: LONG hanya bila close
  4H terakhir yang sudah close penuh **di atas EMA 50 (4H)**; SHORT hanya
  bila **di bawah EMA 50 (4H)**.
- Bila EMA 50 belum tersedia (kurang dari 50 candle MTF sejak awal data)
  → filter dianggap GAGAL (tidak ada trade). Ini hanya memengaruhi
  ~2 hari pertama (1H) / ~8 hari pertama (4H) dari jendela backtest.
- Tidak ada filter tambahan lain. Engulfing tetap skor, bukan syarat.

### 3.4 SL / TP / exit (sama persis dengan dasar)
- SL long = max(low candle entry, EMA 21 15M saat entry); SL short =
  min(high candle entry, EMA 21 15M). R = |entry − SL|.
- TP1 = entry ± 2R (exit di sentuhan pertama TP1 atau SL; bila keduanya
  dalam satu candle, SL menang — konservatif).
- Timeout 48 jam (192 candle 15M): close di harga pasar.
- Satu posisi terbuka per simbol; sinyal selama posisi terbuka dilewati.

### 3.5 Sizing (rekomendasi, sama seperti dasar)
Risiko maks 0,25% modal per trade (max DD dasar ~96R → ~24% drawdown
modal pada 0,25%; bila DD varian MTF lebih kecil, sizing boleh ditinjau
ulang — tapi tidak diubah sebelum forward test membuktikan).

## 4. Kenapa EMA 50 di MTF (bukan EMA 21 lagi, bukan EMA 200)

- EMA 50 di 1H ≈ tren 2 hari terakhir; di 4H ≈ tren 8 hari terakhir.
  Cukup lambat untuk menyaring noise 15M, cukup cepat untuk masih relevan
  dengan holding rata-rata dasar (~1,7 jam) dan timeout 48 jam.
- EMA 21 di MTF sudah diuji di backtest dasar sebagai "bias HTF 1H EMA 21":
  pada varian tanpa screening ia tidak mengubah hasil bermakna
  (+0,003R vs −0,003R). EMA 50 adalah pilihan yang lebih lambat/tegas —
  menguji apakah filter yang lebih lambat bekerja lebih baik.
- EMA 200 terlalu lambat untuk holding < 2 hari (akan menolak hampir semua
  sinyal di awal tren dan mengunci arah berminggu-minggu); tidak diuji.

## 5. Yang diuji (maksimal 2 varian)

| Varian | Screening | Entry 15M | Filter MTF | SL/TP |
|---|---|---|---|---|
| BASE (acuan, sudah ada) | top-3/bottom-3 + vol > $5M | EMA 21 rules, avoid=on | — | TP 2R / SL |
| MTF-1H-EMA50 | sama | sama | 1H close vs EMA 50 (1H) | sama |
| MTF-4H-EMA50 | sama | sama | 4H close vs EMA 50 (4H) | sama |

Metrik per varian: jumlah trade, win rate, avg R, profit factor, total R,
max DD, avg R setelah fee 0,02% / 0,04% round-trip, risiko rata-rata
per trade (%), hold rata-rata (jam). Plus signifikansi: SE avg R
(std / √n) dan jarak dari nol dalam SE.

## 6. Kriteria keputusan

- **LANJUT** (rekomendasikan forward test kertas): varian MTF avg R
  setelah fee 0,02% jelas lebih baik dari dasar (+0,066R) DAN avg R
  sebelum fee lebih tinggi dari +0,162R dengan jarak ≥ 2 SE dari nol,
  tanpa max DD yang jauh lebih besar.
- **TIDAK LANJUT / DITOLAK**: avg R ≤ dasar, atau edge hilang setelah fee,
  atau jumlah trade jatuh terlalu jauh sehingga hasil tidak bermakna
  (n kecil → SE besar). Laporkan jujur apa adanya.
- Keputusan akhir tetap oleh Melatix setelah melihat backtest ini.

## 7. Arsitektur

- `mtf_backtest.py` — backtest kedua varian + hitung-ulang BASE di
  script yang sama (cek konsistensi: harus sama dengan laporan dasar).
  Data: klines Binance UM 15M Jan–Okt 2025 yang sama
  (`../mk-method/data/klines/`), dibaca langsung, tidak diduplikasi.
  Resampling 15M → 1H memakai `mk_rules.resample_1h`; 15M → 4H memakai
  `resample_4h` lokal (pola sama, align 4 jam). Pemetaan candle MTF
  terakhir yang sudah close memakai two-pointer yang sama seperti
  `backtest.py` (candle MTF yang close-nya ≤ close candle sinyal 15M).
- `mtf_scan.py` — scanner live (pola `mk_method_scan.py`): universe
  CoinGecko top 200 → OKX USDT perps → screening top 15 gainers/losers
  vol > $5M → cek sinyal 15M pada candle terakhir yang close → cek
  filter MTF dari candle OKX 1H/4H terakhir yang close (bar=1H / 4H,
  confirm='1') → paper ledger sendiri (`paper_ledger.json` di workdir
  ini — JANGAN sentuh ledger metode #1).
- `BACKTEST-REPORT.md` — hasil + putusan.
- Cron forward test + evaluasi: TIDAK diinstal oleh subagent ini; draf
  body cron diserahkan ke parent setelah backtest.

## 8. Aturan keras

- Paper/backtest saja. Tanpa API key, tanpa order, tanpa deposit.
- Data crash 20–21 Nov 2026 dikecualikan (di luar jendela backtest
  Jan–Okt 2025; scanner live memakai data saat ini).
- Jangan klaim edge bila tidak ada. Bila MTF filter memperburuk hasil,
  katakan begitu.
