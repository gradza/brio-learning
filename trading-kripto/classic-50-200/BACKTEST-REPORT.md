# Backtest Report — Metode Klasik 50/200 (benchmark)

Per 24 Nov 2026. Perintah Melatix 24 Nov 07:30 WIB (EMA atau SMA — diuji
keduanya). Definisi kuantitatif penuh: `METHOD-PLAN.md`. **Status
(perubahan rencana Melatix 07:34 WIB): BACKTEST SAJA — tidak ada forward
test, scanner live, cron, atau registrasi Space.**

## Setup (apples-to-apples sebisa mungkin)

- Data: klines 1d Binance USDT-perpetual ASLI dari arsip publik
  `data.binance.vision` (435 file bulanan, Jun 2023–Okt 2025,
  13.260 candle, 884 per simbol). Semua `ts % 86400000 == 0` —
  sejajar 00:00 UTC, terverifikasi (bukan diasumsikan).
- Simbol: BTC, ETH, SOL + 12 alt liquid yang sama dengan metode #1/MTF
  (XRP, DOGE, ADA, LINK, AVAX, LTC, DOT, NEAR, ATOM, UNI, ARB, OP).
- Warmup Jun–Des 2023 untuk MA200; jendela evaluasi 1 Jan 2024–31 Okt 2025.
  Crash 20–21 Nov 2026 dikecualikan (di luar jendela).
- Entry di close candle golden cross; SL = low candle cross; TP1 2R;
  exit death-cross di close / timeout 90 hari; SL menang bila seri.
  Satu posisi per simbol.
- Verifikasi: (1) EMA seed dicek — EMA50[49] == rata-rata 50 close pertama
  (persis). (2) Trade pertama EMA (LTC, 5 Mar 2024) dicek manual dengan
  tangan: golden cross valid (MA50 73,70 > MA200 73,56; hari sebelumnya
  73,36 < 73,48), entry 81,96, SL 70,52, TP 104,84, exit 11 Mar 2024
  high 105,86 ≥ TP → +2R, hold 6 hari — semua benar. (3) Jumlah golden
  cross di jendela dihitung independen: 29 — persis sama dengan jumlah
  trade EMA (tidak ada sinyal yang hilang/terduplikasi).

## Hasil

| Varian | Trade | Win rate | Avg R | SE | z vs 0 | CI 95% | PF | Max DD | Total R |
|---|---|---|---|---|---|---|---|---|---|
| BASE screened (metode #1) | 3.845 | 38,73% | **+0,162** | 0,024 | 6,9 | [+0,115, +0,209] | 1,264 | 96R | +622R |
| MTF-1H-EMA50 | 2.424 | 39,23% | **+0,177** | 0,030 | 6,0 | [+0,118, +0,236] | 1,291 | 59R | +429R |
| **EMA 50/200** | **29** | **44,83%** | **+0,345** | 0,282 | 1,22 | **[−0,208, +0,898]** | 1,625 | 5R | +10,0R |
| **SMA 50/200** | **33** | **27,27%** | **−0,182** | 0,236 | −0,77 | **[−0,645, +0,281]** | 0,750 | 11R | −6,0R |

Setelah fee (round-trip):

| Varian | Fee 0,02% → avg R | Fee 0,1% (spot) → avg R | Risiko/trade | Hold rata-rata |
|---|---|---|---|---|
| BASE screened | +0,066R | — | 0,618% | 1,7 jam |
| MTF-1H-EMA50 | +0,107R | — | 0,674% | 1,7 jam |
| **EMA 50/200** | **+0,338R** | **+0,311R** | 6,82% | 6,24 hari |
| **SMA 50/200** | **−0,190R** | **−0,224R** | 4,19% | 2,61 hari |

Alasan close — EMA: TP 13 / SL 16 / death-cross 0 / timeout 0.
Alasan close — SMA: TP 9 / SL 24 / death-cross 0 / timeout 0.

## Analisis jujur

**1. EMA 50/200: angka tertinggi, bukti terlemah.**
- Avg R +0,345R adalah angka tertinggi dari semua metode yang diuji
  (dasar +0,162R, MTF-1H +0,177R) — tapi dengan n=29 dan SE 0,282R,
  CI 95% adalah [−0,208, +0,898]: mencakup NOL dan mencakup avg R dasar.
  z=1,22 — jauh dari signifikan. Selisih vs dasar (+0,183R) hanya ~0,65
  SE dari selisih (±0,283R). **Tidak ada dasar untuk mengklaim klasik
  EMA lebih baik dari metode 15M.**
- Win rate 44,83% di atas breakeven 33,3% untuk payoff 2R:1R — itu yang
  membuat avg R positif. Tapi 13 menang dari 29: satu trade saja
  berbalik mengubah avg R sebesar ~0,1R.
- Total +10R dalam 22 bulan dari 29 trade — imbal hasil per trade
  terlihat besar, tapi ini 29 trade dalam hampir 2 tahun, bukan mesin
  yang bisa diulang tiap minggu.

**2. SMA 50/200: negatif, dan lebih buruk dari EMA secara konsisten.**
- Avg R −0,182R (z=−0,77, juga tidak signifikan — CI mencakup 0), tapi
  semua tanda mengarah ke bawah: win rate 27,27% (di bawah breakeven
  33,3%), PF 0,75, 24 SL vs 9 TP. Selisih EMA−SMA = +0,527R, ~1,4 SE
  dari selisih (±0,368R) — belum signifikan, tapi arahnya konsisten:
  EMA memberi sinyal lebih awal dan lebih sedikit whipsaw.
- Distribusi per simbol merata di kedua varian (tidak ada satu koin yang
  mendominasi hasil). BTC: 0 trade EMA (sudah di atas MA200 sepanjang
  jendela — tidak ada golden cross baru), 2 trade SMA (keduanya −1R).

**3. Temuan struktural: death-cross exit TIDAK PERNAH terpicu.**
- Di jendela ini ada 37 death cross (EMA), tapi 0 dari 29 trade EMA
  dan 0 dari 33 trade SMA yang keluar lewat death cross. Semua trade
  sudah selesai lewat TP/SL dulu (hold rata-rata 6,2 hari EMA / 2,6 hari
  SMA — death cross baru terjadi berminggu-minggu kemudian).
- Artinya: **dengan kerangka SL = low candle sinyal + TP 2R, metode ini
  BUKAN trade tren** — ia berperilaku seperti trade breakout jangka
  pendek yang kebetulan dipicu oleh cross. Uji ini mengukur "entry
  golden-cross + exit 2R/SL", bukan metode klasik textbook
  (beli di golden cross, jual di death cross, tanpa TP/SL).
- Bila Melatix mau benchmark yang benar-benar klasik (exit HANYA di
  death cross, diukur dalam % return), itu backtest varian tambahan
  yang lain — belum dikerjakan di sini.

**4. Fee hampir tidak relevan di sini; risiko per trade yang besar.**
- Risiko rata-rata per trade 6,82% (EMA) vs 0,62% (metode 15M) — SL
  candle daily memang lebar. Biaya fee dalam R jadi kecil
  (0,1% / 6,82% ≈ 0,015R per trade). Fee tidak mengubah kesimpulan.
- Sebaliknya, sizing jadi soal utama: pada risiko 1% modal per trade,
  ukuran posisi ≈ 15% modal (EMA). Max DD 5R ≈ 5% modal pada risiko
  1%/trade — kecil dalam R, tapi hanya karena n kecil.

**5. Perbandingan yang adil: frekuensi vs kualitas.**
- Metode 15M: ~3.800 trade / 10 bulan ≈ 13 trade/hari, avg +0,16R,
  terbukti signifikan (z≈7). Klasik EMA: 29 trade / 22 bulan ≈ 1,3
  trade/bulan, avg +0,34R, tidak signifikan (z=1,2).
- Benchmark ini tidak menggantikan metode 15M — ia menjawab pertanyaan
  yang berbeda: "apakah ada sinyal lambat yang sepadan?" Jawabannya:
  belum terbukti; angka kasarnya menarik tapi buktinya terlalu tipis.

## Putusan

- **Pemenang benchmark: EMA 50/200** — avg R, win rate, dan PF semuanya
  lebih baik dari SMA 50/200. SMA 50/200 ditolak sebagai benchmark
  (avg R negatif, PF 0,75).
- **Tapi EMA 50/200 TIDAK terbukti mengalahkan metode #1 atau MTF-1H.**
  Keunggulan angka kasarnya (+0,345R vs +0,162R) tidak signifikan
  secara statistik (CI tumpang tindih penuh). Jangan jalankan metode ini
  dengan keyakinan bahwa ia lebih baik — jalankan (bila mau) sebagai
  diversifikasi sinyal lambat dengan ukuran kecil, bukan sebagai pengganti.
- **Tidak ada forward test** (perintah Melatix 07:34 WIB). Alasan yang
  sama tetap berlaku: ~1,3 sinyal/bulan → jendela 24–28 Nov hampir pasti
  0 sinyal. Backtest ini adalah pembandingnya.
- Tindak lanjut yang disarankan (bila Melatix mau): varian "klasik murni"
  — entry golden cross, exit HANYA death cross, tanpa TP/SL/timeout,
  diukur dalam % return — untuk menguji metode textbook yang sebenarnya.

## Keterbatasan (jujur)

- n=29/33 — interval kepercayaan lebar; satu-dua trade mengubah kesimpulan.
- Entry diasumsikan ter-fill di close (bias optimistis, sama di semua varian).
- Tanpa slippage; fee dihitung terpisah per trade (fee / risk_pct).
- Periode Jan 2024–Okt 2025 satu rezim (mayoritas bullish); golden cross
  di pasar bearish multi-bulan belum teruji di sini.
- SL = low candle sinyal membuat risiko per trade sangat bervariasi
  (0,27%–18,01%): satu trade XRP berisiko 18% (cross candle yang sangat
  lebar). Sizing per trade harus disesuaikan dengan risiko aktual, bukan
  rata-rata.
- Pemilihan EMA vs SMA dilakukan setelah melihat hasil — bias seleksi
  ringan; tapi kedua varian dihitung sebelum putusan, dan SMA memang
  negatif di semua metrik, jadi putusan tidak bergantung pada satu angka.

## File

- `METHOD-PLAN.md`, `classic_rules.py`, `classic_backtest.py`
- `backtest_results.json`, `backtest_trades_ema50_200.json`,
  `backtest_trades_sma50_200.json`
- `data/klines/` — 435 zip klines Binance UM 1d Jun 2023–Okt 2025;
  `data/<SYM>.json` — 15 simbol × 884 candle daily (13.260 total)

---

## Versi textbook (exit hanya death cross)

Per 24 Nov 2026. Perintah Melatix 24 Nov 07:56 WIB ("Ya, uji versi
textbook"). Tindak lanjut dari temuan struktural di atas (death-cross
exit tidak pernah terpicu pada varian SL/TP). Script:
`textbook_backtest.py`; hasil mentah: `backtest_textbook_results.json`,
`backtest_textbook_trades_<varian>.json`,
`backtest_textbook_open_<varian>.json`.

### Definisi (beda dari varian SL/TP)

- Daily, LONG-ONLY. Entry: golden cross (MA50 memotong ke atas MA200)
  pada close daily, masuk di close hari cross. Exit: **HANYA death
  cross** pada close daily, keluar di close hari cross. **TANPA TP,
  TANPA SL, TANPA timeout.**
- Diukur dalam **% RETURN** (bukan R — tanpa SL tidak ada satuan risiko).
- Data, jendela (Jan 2024–Okt 2025), dan 15 simbol SAMA. Alignment UTC
  diverifikasi ulang (semua `ts % 86400000 == 0`).
- Trade yang masih terbuka di akhir jendela (31 Okt 2025) **TIDAK**
  dihitung sebagai trade selesai — dilaporkan terpisah sebagai posisi
  terbuka (mark-to-market di close terakhir) dan tidak masuk avg/win
  rate. Catatan: angka return portofolio compounded di bawah SUDAH
  mencakup posisi terbuka pada nilai MTM-nya.
- Return portofolio compounded: equal-weight 15 simbol, tiap simbol
  mulai dari 1,0 pada 1 Jan 2024; saat posisi terbuka, ekuitas simbol
  mengikuti harga/entry; saat flat, ekuitas diam; saat exit, ekuitas
  terkunci di harga exit. Max DD dihitung dari kurva ekuitas portofolio
  harian tersebut.

### Hasil

| Varian | Trade selesai | Win rate | Avg return/trade | SE | z vs 0 | CI 95% | Total (jumlah) | Portofolio compounded | Max DD | Hold rata-rata |
|---|---|---|---|---|---|---|---|---|---|---|
| **EMA 50/200 textbook** | **24** | **4,17% (1/24)** | **−20,94%** | 3,20 | −6,54 | [−27,22%, −14,67%] | −502,67% | **−20,82%** | 49,07% | 72,1 hari |
| **SMA 50/200 textbook** | **23** | **8,70% (2/23)** | **−15,52%** | 15,26 | −1,02 | [−45,43%, +14,39%] | −356,94% | **−32,47%** | 55,91% | 97,8 hari |
| Buy-and-hold (rata-rata 15 simbol) | — | — | — | — | — | — | — | **+18,53%** | 57,32% | — |

Best/worst trade — EMA: terbaik +17,08% (DOGE, masuk 25 Okt 2024,
keluar 10 Mar 2025), terburuk −51,74% (ARB, masuk 23 Agu 2025, keluar
10 Okt 2025). SMA: terbaik **+309,07%** (XRP, masuk 20 Agu 2024,
keluar 2 Mei 2025, hold 271 hari), terburuk −57,66% (OP).
Profit factor — EMA 0,033; SMA 0,474. Setelah fee: hampir tidak
berpengaruh (fee 0,1% round-trip hanya menggeser avg −0,1 poin;
EMA −21,04%, SMA −15,62%). Time in market — EMA 24,88%, SMA 31,8%.

Posisi terbuka di akhir jendela (MTM, tidak masuk avg/win rate) —
EMA (5): XRP masuk 12 Nov 2024 **+255,86%**, ETH masuk 10 Jul 2025
+30,36%, LTC −18,25%, SOL −9,06%, LINK −3,75%. SMA (10): ETH
+60,02%, SOL +14,11%, sisanya negatif (BTC −1,89%, XRP −29,41%,
LTC −19,98%, LINK −21,45%, DOGE −20,94%, ADA −32,70%, AVAX −23,09%,
NEAR −22,30%).

Konsistensi sinyal (verifikasi): EMA 29 golden cross di jendela =
24 selesai + 5 terbuka; SMA 33 = 23 + 10. Death cross di jendela:
37 (sama dengan hitungan independen pada laporan SL/TP).
Verifikasi manual: trade LTC pertama EMA (masuk 5 Mar 2024, 81,96 —
golden cross valid, MA50 73,70 > MA200 73,56; hari sebelumnya 73,36 <
73,48) keluar death cross 23 Jun 2024 di 73,35 → −10,51% — benar.
Ekuitas akhir per simbol dijumlah ulang dengan tangan (rata-rata
ekuivalen dengan compounded portofolio yang dilaporkan). B&H BTC
dicek: close 1 Jan 2024 = 44.230,2; close 31 Okt 2025 = 109.557,3 →
+147,70% — benar.

### Pembanding: textbook vs SL/TP (varian lama, dihitung ulang dalam %)

| Varian | Avg return/trade | Total (jumlah) | Win rate |
|---|---|---|---|
| EMA 50/200 SL/TP (TP 2R / SL low candle) | **+3,61%** | +104,57% | 44,83% |
| EMA 50/200 textbook (exit hanya death cross) | **−20,94%** | −502,67% | 4,17% |
| SMA 50/200 SL/TP | −0,26% | −8,68% | 27,27% |
| SMA 50/200 textbook | −15,52% | −356,94% | 8,70% |

### Analisis jujur

**1. Textbook KALAH TELAK dari buy-and-hold.**
Portofolio compounded EMA −20,82% vs B&H +18,53% (selisih ≈ −39
poin); SMA −32,47% (selisih ≈ −51 poin). Strategi ini menghabiskan
~70% waktu di luar pasar (time in market 25–32%) — melewatkan
kenaikan pasar — tapi justru menangkap penurunannya. BTC, kontributor
B&H terbesar (+147,70%), **tidak pernah ditrade oleh EMA textbook**
(0 golden cross di jendela — BTC sudah di atas MA200 sepanjang
jendela; ekuitas BTC diam di 1,0 sementara B&H melesat).

**2. EMA textbook negatif secara SIGNIFIKAN per trade — dengan catatan.**
Avg −20,94%/trade, z = −6,54, CI 95% [−27,2%, −14,7%] tidak mencakup
nol. Tapi jangan over-baca z ini: 24 trade-nya mengelompok di satu
rezim yang sama (mayoritas masuk Nov–Des 2024, keluar Jan–Apr 2025),
jadi ukuran sampel efektifnya lebih kecil dari 24 — signifikansi
sebenarnya lebih lemah dari yang ditunjukkan z. Yang kokoh adalah
arahnya: hanya 1 dari 24 trade yang untung.
SMA textbook tidak signifikan (z = −1,02) hanya karena satu outlier
XRP +309% yang membengkakkan SE menjadi 15,26 — tanpa trade XRP itu,
avg SMA menjadi −30,27%/trade (22 trade). Jadi "SMA kalah lebih
sedikit per trade" adalah artefak satu trade, bukan keunggulan.

**3. Mekanismenya: cross yang lagging membeli di puncak, menjual di lembah.**
Golden cross menyala SETELAH harga sudah naik (MA50 butuh waktu
memotong ke atas MA200); death cross menyala SETELAH harga sudah
jatuh. Di jendela ini, sebagian besar golden cross menyala Nov–Des
2024 — tepat di puncak reli akhir tahun — dan death cross menyala
Jan–Apr 2025 — setelah penurunan berbulan-bulan. Hasilnya: beli
mahal, jual murah, berulang-ulang. Ini bukan kebetulan statistik;
ini sifat struktural indikator lagging di pasar yang berbalik arah.

**4. Yang menentukan adalah EXIT, bukan entry.**
Entry-nya PERSIS SAMA dengan varian SL/TP — sinyal golden cross yang
sama, 29 trade EMA yang sama. Bedanya hanya exit: TP 2R/SL memberi
avg **+3,61%** per trade; hold sampai death cross memberi
**−20,94%** per trade. Selisih ~24,5 poin per trade berasal
sepenuhnya dari aturan keluar. "Beli di golden cross" tidak pernah
diuji sendirian — yang diuji selalu pasangan entry+exit, dan di sini
exit-lah yang memutuskan.

**5. Drawdown mirip B&H, return jauh lebih buruk.**
Max DD textbook 49–56% vs B&H 57% — strategi ini menanggung
drawdown yang sama besarnya dengan sekadar hold, tapi dengan return
negatif. Secara risk-adjusted, textbook strictly lebih buruk daripada
hold: risiko yang sama, hasil yang jauh lebih jelek.

### Putusan (textbook)

- **Metode klasik textbook (beli golden cross, jual death cross,
  tanpa TP/SL) TIDAK mengalahkan buy-and-hold — ia menghancurkan
  nilai dibanding hold** (−20,82% EMA / −32,47% SMA vs +18,53% B&H
  dalam 22 bulan yang sama). Jangan jalankan metode ini.
- **EMA "menang" atas SMA hanya dalam arti kalah lebih sedikit**
  pada return portofolio (−20,82% vs −32,47%). Pada avg per trade,
  SMA terlihat lebih baik (−15,52% vs −20,94%) semata karena satu
  outlier XRP +309%. Tidak ada varian textbook yang layak.
- **Pelajaran utamanya untuk metode Brio sendiri:** exit rule adalah
  komponen yang paling menentukan. Entry golden cross yang sama bisa
  menghasilkan +3,61% atau −20,94% per trade tergantung exit-nya.
  Setiap metode yang disusun (termasuk metode Brio di cron
  own-method-compose) harus menguji exit-nya sama seriusnya dengan
  entry-nya — TP/SL/timeout bukan detail, melainkan inti.
- Tidak ada forward test (backtest saja, sesuai perintah).
  ~1,3 sinyal/bulan tetap berlaku; textbook bahkan tidak akan memberi
  sinyal baru yang berarti dalam jendela pendek.

### File (tambahan)

- `textbook_backtest.py`, `backtest_textbook_results.json`,
  `backtest_textbook_trades_ema50_200_textbook.json`,
  `backtest_textbook_trades_sma50_200_textbook.json`,
  `backtest_textbook_open_ema50_200_textbook.json`,
  `backtest_textbook_open_sma50_200_textbook.json`

## Analisis exit: MFE/ATH + grid SL/TP

Per 24 Nov 2026. Pertanyaan Melatix 08:56 WIB (membalas hasil textbook):
"kalau buy and hold lumayan bagus, berarti masalah di strategi exit ya?
setidaknya entry-timing cukup oke. perlu perlonggar SL dan/atau perkecil TP
(atau malah dilepas TP-nya jadi hold & TP manual) — cek diantara entry dan
harga terakhir (sekarang) pernah ATH dgn kondisi bgmn. (worthed tdk ngecek
begitu?)"

**Jawaban singkat: YA, worth it — ini analisis MFE (max favorable
excursion), alat standar untuk memisahkan kualitas entry vs exit. Dan
jawabannya tegas: masalahnya memang di exit, entry-timing memang oke.**

### Data & konvensi (baca dulu sebelum percaya angka)

- Jendela backtest varian TIDAK berubah: Jan 2024–Okt 2025, 15 simbol,
  data Binance 1d. Semua angka grid apel-ke-apel dengan varian lama.
- Perpanjangan ke "sekarang" (24 Nov 2026) HANYA untuk analisis ATH:
  OKX spot `1Dutc`, 390 candle/simbol, 31 Okt 2025–24 Nov 2026 (candle
  terakhir 24 Nov masih berjalan — close-nya = harga terakhir saat ini).
  Kontinuitas terverifikasi: close OKX vs Binance 31 Okt 2025 berbeda
  maks 0,104% (15 simbol) — pergantian sumber bisa diabaikan.
- **Bug fetch yang ditemukan & diperbaiki:** putaran pertama memakai
  `/market/candles` + `before` — OKX mengabaikan `before` di endpoint itu,
  jadi ekstensi hanya berisi 100 hari terakhir (17 Agu–24 Nov 2026).
  Perbaikan: `/market/history-candles` + `after` (semantik OKX:
  `after=<ts>` mengembalikan candle LEBIH TUA dari ts — terbalik dari
  dugaan; terverifikasi empiris). Setelah perbaikan, agregat ATH hampir
  tidak berubah (retrace median 83,37% → 84,28%) — kesimpulan kokoh.
- Crash 20–21 Nov 2026 ada di dalam perpanjangan. Harga "sekarang"
  (BTC 60.862, −44,4% dari 31 Okt; ETH −55,8%; SOL −61,7%; XRP −62,2%;
  DOGE −69,6%) adalah harga PASCA-crash. Untuk memisahkan efek crash,
  retrace juga dilaporkan ke 31 Okt 2025 (pra-crash).
- Konvensi: R0 = entry − low candle cross (satuan risiko awal). Bila SL
  dilebarkan, R aktual = entry − SL aktual dan TP = entry + TP_mult ×
  R aktual. Bila tanpa SL, TP memakai R0. Trailing ("TP manual"):
  keluar di close hari pertama yang close-nya retrace X% dari close
  tertinggi sejak entry (X = 10/20/30%). Timeout 90 hari dipertahankan
  di semua varian grid kecuali yang dinyatakan tanpa timeout.

### 1. MFE/MAE — apakah entry-timing oke?

MFE = seberapa jauh harga bergerak menguntungkan SETELAH entry (sebelum
trade selesai); MAE = seberapa jauh bergerak merugikan. Bila MFE besar
tapi hasil akhir buruk → entry bagus, exit yang merusak.

| Set trade (EMA) | n | MFE median | MFE mean | MFE ≥2R | MAE median | Hari ke MFE (median) |
|---|---|---|---|---|---|---|
| SL/TP (TP 2R / SL 1x) | 29 | +9,22% / **2,08R** | +12,90% / 2,03R | 16/29 | −5,40% / −1,06R | 2 hari |
| Textbook (exit death cross) | 24 | +23,70% / **4,13R** | +43,96% / 9,84R | 19/24 | −31,92% / −5,04R | 16,5 hari |
| Textbook, masih terbuka | 5 | +55,62% / 10,21R | +116,68% / 11,62R | 5/5 | −31,34% / −5,36R | 58 hari |

- **Semua entry pergi menguntungkan: 29/29 (SL/TP) dan 24/24 (textbook)
  punya MFE > 0.** Entry-timing golden cross memang oke — median
  gerakannya +2,08R bahkan di dalam trade SL/TP yang singkat, dan
  +4,13R bila dibiarkan berjalan (textbook).
- Gerakannya datang CEPAT: median 2 hari sampai MFE pada varian SL/TP.
  Golden cross adalah sinyal momentum burst, bukan tren lambat.
- Harga yang dibayar bila hold tanpa pelindung: MAE median −5,04R
  (textbook) vs −1,06R (SL/TP). Menahan tanpa SL berarti menahan
  drawdown intra-trade −32% (median) demi MFE +24%.
- Detail jujur: 16/29 trade SL/TP mencapai MFE ≥2R tapi hanya 13 yang
  tutup di TP — 3 trade menyentuh SL dan TP di hari yang sama dan SL
  menang tie-break (aturan konservatif yang sama seperti backtest lain).

### 2. ATH antara entry dan sekarang — pernah ATH, lalu apa?

Untuk tiap entry (EMA, n=29): puncak tertinggi antara entry dan 24 Nov
2026, apakah itu ATH baru (vs seluruh histori Jun 2023–entry), dan apa
yang terjadi setelah puncak.

| Agregat (EMA, 29 entry) | Nilai |
|---|---|
| Pernah ATH baru setelah entry | **14/29 (48%)** |
| Puncak dari entry (median / mean / maks) | **+54,2%** / +128,2% / +510,7% (XRP) |
| Hari entry → puncak (median) | 29 hari |
| Retrace setelah puncak → sekarang (median) | 84,28% |
| Retrace setelah puncak → 31 Okt 2025 pra-crash (median) | 44,31% |
| Harga sekarang vs entry (median) | −56,92%; masih di atas entry: 4/29 |
| Kembali di bawah entry setelah puncak | **25/29 (86%)** |
| SMA (33 entry): ATH baru 14/33; puncak median +43,4%; retrace median 81,6% | — |

- **Pengecekan ATH ini worth it — ia membuktikan dua hal sekaligus:**
  entry menangkap gerakan besar (separuh entry kemudian mencetak ATH
  baru, median puncak +54% dalam ~1 bulan), DAN puncak itu hampir selalu
  dikembalikan (86% jatuh kembali di bawah harga entry).
- Ini BUKAN artefak crash: retrace median sudah 44,31% pada 31 Okt 2025
  (pra-crash). Crash Nov 2026 hanya memperdalam retrace yang memang
  sudah terjadi (84,28% ke sekarang).
- Pengecualian: XRP (4 entry; puncak +420–511% pada 18 Jul 2025, masih
  +34–58% di atas entry sekarang) — satu-satunya simbol yang puncaknya
  bertahan di atas entry sampai sekarang.

### 3. Grid exit — SL × TP × death-cross × trailing (entry SAMA)

84 kombinasi per varian (EMA + SMA). Baseline direproduksi persis
(29 trade, avg +3,6058%/trade) sebelum grid dijalankan.

| Kombinasi (EMA, n=29) | Win | Avg/trade | Total | Comp.* | PF | MDD | Hold |
|---|---|---|---|---|---|---|---|
| **Baseline: SL 1x, TP 2R, DC, 90d** | 44,8% | **+3,61%** | +104,6% | +6,62% | 2,08 | 2,02% | 6,2d |
| SL 1x, TP 1R (perkecil TP) | 55,2% | +0,97% | +28,3% | +1,58% | 1,33 | 2,14% | 5,2d |
| SL 1x, TP 1,5R | 51,7% | +2,72% | +78,9% | +4,85% | 1,91 | 2,08% | 5,8d |
| SL 1x, TP 3R | 34,5% | +2,82% | +81,7% | +4,83% | 1,69 | 5,46% | 11,1d |
| SL 1x, tanpa TP | 17,2% | +11,31% | +328,1% | +16,52% | 3,22 | 19,13% | 27,6d |
| SL 2x, TP 2R (perlonggar SL) | 37,9% | +4,34% | +125,9% | +6,45% | 1,67 | 9,33% | 15,2d |
| SL 3x, TP 2R | 37,9% | +3,56% | +103,3% | +2,88% | 1,36 | 18,16% | 26,8d |
| SL di bawah MA200, TP 2R | 44,8% | +4,48% | +130,0% | +7,62% | 1,43 | 15,54% | 19,4d |
| Tanpa SL, TP 2R | 82,8% | +5,46% | +158,2% | +13,01% | 2,06 | 6,97% | 15,1d |
| SL 2x, tanpa TP | 24,1% | +10,78% | +312,5% | +13,31% | 2,35 | 23,79% | 36,7d |
| Textbook + timeout 90d (tanpa SL/TP, DC) | 24,1% | +1,78% | +51,7% | −5,71% | 1,11 | 38,98% | 67,9d |
| **SL 1x + trailing 20%, tanpa TP, 90d** | 24,1% | **+14,64%** | **+424,5%** | **+23,13%** | **4,14** | 14,97% | 18,0d |
| Tanpa SL + trailing 20%, 90d | 41,4% | +15,08% | +437,4% | +21,40% | 2,89 | 23,47% | 32,0d |
| SL 1x + trailing 10%, 90d | 34,5% | +10,34% | +299,7% | +18,69% | 3,85 | 8,85% | 8,0d |
| SL 1x + trailing 30%, 90d | 20,7% | +12,56% | +364,4% | +18,93% | 3,58 | 18,07% | 23,4d |
| SL 1x + trailing 20%, tanpa timeout | 24,1% | +13,81% | +400,6% | +21,70% | 3,96 | 14,97% | 18,0d |

\* Comp. = return portofolio compounded (equal-weight 15 simbol, kurva
ekuitas seperti textbook). Pembanding: buy-and-hold +18,53% (comp.),
MDD 57,32%; baseline SL/TP comp. +6,62% (di BAWAH hold); textbook murni
−20,82% (24 trade selesai, tanpa timeout).

Bacaan grid (EMA):

- **Perkecil TP justru memperburuk:** TP 1R (+0,97%) < TP 1,5R (+2,72%)
  < TP 2R (+3,61%). Melawan intuisi — TP kecil memotong pemenang
  sebelum mereka membayar 16 kekalahan SL.
- **Perlonggar SL membantu sedikit:** SL 2x (+4,34%), SL MA200 (+4,48%),
  tanpa SL + TP 2R (+5,46%) — semuanya di atas baseline, tapi lompatannya
  kecil. SL 3x sudah terlalu longgar (+3,56%, MDD 18,16%).
- **Menghapus TP adalah lompatan besar:** SL 1x tanpa TP +11,31%
  (comp. +16,52%) vs baseline +3,61% (comp. +6,62%). TP tetap adalah
  pembatas utama — ia memenggal MFE median 2,08R tepat di 2R.
- **Trailing 20% ("TP manual") adalah yang terbaik:** SL 1x + trailing
  20% → avg +14,64%, comp. **+23,13% (di ATAS buy-and-hold +18,53%)**,
  PF 4,14, MDD 14,97% (jauh di bawah hold 57%). Trailing 10% terlalu
  ketat (+10,34%), 30% terlalu longgar (+12,56%). Tanpa timeout hampir
  sama (+13,81%) — timeout 90d nyaris tidak berpengaruh bila trailing
  sudah ada.
- **Exit death-cross nyaris tidak relevan:** hasil DC ya/tidak IDENTIK
  di hampir semua kombinasi — death cross hampir tidak pernah terpicu
  sebelum SL/TP/trailing/timeout. Mengonfirmasi temuan lama (0 exit
  death-cross pada varian SL/TP awal).
- **Catatan grid "textbook":** baris textbook di grid memakai timeout
  90d (+1,78%) — berbeda dari textbook murni (−20,94%). Timeout saja
  sudah menyelamatkan sebagian besar kerusakan: ia memotong trade yang
  berdarah berbulan-bulan sebelum death cross datang.
- SMA: trailing juga membantu (terbaik: tanpa SL + trailing 10% →
  +5,71% avg, comp. +11,42%) tapi tetap di bawah B&H dan jauh di bawah
  EMA. SMA tetap ditolak sebagai varian.

### 4. Sensitivitas — apakah trailing 20% cuma satu trade XRP?

Tidak. Tapi median trade tetap kalah — ini sistem trend-following klasik
(sedikit pemenang besar).

| Varian (EMA) | Avg | Median/trade | Comp. | Avg tanpa trade terbaik | Avg tanpa XRP (n=25) |
|---|---|---|---|---|---|
| SL 1x + trailing 20%, 90d | +14,64% | −4,71% | +23,13% | +7,81% | **+9,72%** |
| Tanpa SL + trailing 20%, 90d | +15,08% | −4,21% | +21,40% | +8,27% | +11,03% |
| SL 1x tanpa TP (tanpa trailing) | +11,31% | −5,17% | +16,52% | +3,01% | +4,35% |
| Baseline SL 1x TP 2R | +3,61% | −1,08% | +6,62% | +2,64% | +3,21% |

- Edge trailing bertahan tanpa XRP (+9,72% vs baseline +3,61%) dan
  tanpa trade terbaik (+7,81%). Pemenangnya: XRP +205,7%, DOGE +172,2%,
  ADA +67,0%, ETH +53,3%, LINK +37,5%, AVAX +13,1%, NEAR +10,9%.
- **Tapi konsentrasinya satu rezim:** 5 dari 7 pemenang masuk 25 Okt–
  22 Nov 2024 (reli pasca-pemilu AS) + 1 ETH Jul 2025. Sampai ada
  validasi out-of-sample (jendela lain / forward test), ini tetap
  temuan satu rezim, bukan keunggulan terbukti.

### 5. Jawaban 4 pertanyaan Melatix

**(a) Apakah masalahnya memang di exit? YA — terbukti kuantitatif.**
Entry yang sama persis (29 sinyal golden cross yang sama) memberi
+3,61%/trade dengan SL/TP, +1,78% textbook+timeout, −20,94% textbook
murni, dan +14,64% dengan trailing 20%. Selisih ~35 poin/trade antara
textbook dan trailing berasal SEPENUHNYA dari aturan keluar. Exit-lah
yang menentukan, bukan entry.

**(b) Apakah entry-timing cukup oke? YA.** 29/29 entry bergerak
menguntungkan (MFE median 2,08R di dalam trade, 4,13R bila dibiarkan);
14/29 kemudian mencetak ATH baru dengan puncak median +54,2% dalam
~29 hari. Entry menangkap gerakan — yang gagal adalah mempertahankannya.

**(c) Apakah pengecekan ATH ini worth it? YA — ia membuktikan dua hal
yang backtest biasa tidak tunjukkan:** (1) puncak itu nyata dan besar
(median +54%), jadi bukan entry yang lemah; (2) puncak itu hampir selalu
dikembalikan (86% jatuh di bawah entry; retrace median 44% bahkan
sebelum crash Nov 2026) — jadi "hold & TP manual" HANYA bekerja bila
TP manualnya disiplin (trailing), bukan hold pasif. Tanpa pengecekan ATH,
dua fakta ini tidak terlihat.

**(d) Rekomendasi konkret: SL 1x (low candle cross) + trailing 20%
dari close tertinggi, tanpa TP tetap, timeout 90d — TAPI TETAP JANGAN
DIJALANKAN dengan uang sungguhan.** Alasan: (1) n=29, pemenang
terkonsentrasi satu rezim (Nov–Des 2024); (2) median trade tetap kalah
(−4,71%) — sistem ini butuh disiplin menahan 22 kekalahan kecil demi
7 pemenang besar; (3) belum ada validasi out-of-sample. Versi textbook
murni (exit hanya death cross) JANGAN PERNAH dijalankan (−20,94%).
Bila mau dilanjutkan: forward test kertas varian trailing selama
berbulan-bulan (sinyal daily jarang — ~1,3/bulan — jadi ini komitmen
panjang, bukan 1–2 minggu), atau simpan sebagai benchmark yang sudah
dipelajari. Metode 15M (dasar + MTF) tetap kandidat live yang lebih
cepat diuji.

### File (tambahan)

- `mfe_grid.py` — MFE/MAE + ATH (ekstensi OKX) + grid SL/TP + trailing.
- `analyze_mfe_grid.py` — agregat untuk laporan ini.
- `backtest_mfe_ath_results.json` — per-trade MFE/MAE/ATH (EMA 58 baris,
  SMA 66 baris).
- `backtest_mfe_grid_results.json` — 84 kombinasi × 2 varian.
- `backtest_mfe_grid_sensitivity.json` — sensitivitas top combo.
- `data_okx_ext/<SYM>.json` — ekstensi OKX spot 1Dutc 31 Okt 2025–
  24 Nov 2026 (390 candle/simbol).
