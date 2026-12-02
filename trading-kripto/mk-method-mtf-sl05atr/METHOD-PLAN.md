# METHOD-PLAN — MK-MTF 1H EMA50 varian SL 0.5ATR (paper test paralel)

Per 24 Nov 2026. Perintah Melatix 24 Nov 10:49 WIB: "Jalankan paralel
sekarang" (menjawab tawaran backtest varian SL). Varian ini = metode #2
(MK-MTF 1H EMA50) dengan SATU perubahan: aturan SL.

## 1. Aturan SL persis (replikasi backtest)

Sumber: `sl_price('ema21-0.5atr')` di
`../mk-method/sl_variants_backtest.py`, diimplementasikan di `mk_rules.py`
(fungsi `compute_levels_sl05atr`, salinan lokal di workdir ini):

- LONG:  SL = EMA21(15M) − 0,5 × ATR(14) 15M
- SHORT: SL = EMA21(15M) + 0,5 × ATR(14) 15M
- ATR = Wilder's ATR(14) pada candle 15M (`R.atr` — sama dengan backtest).
- TIDAK ada floor/cap. Satu-satunya guard: degenerate-risk — sinyal
  dilewati bila risk ≤ 0 atau risk/entry < 0,00001 (sama seperti backtest).
- TP1 = entry ± 2R, TP2 = entry ± 3R, dengan R = |entry − SL| yang BARU
  (risiko lebih besar → TP1/TP2 lebih jauh dari entry daripada baseline).

Verifikasi pada candle sinyal nyata 24 Nov (script /tmp/verify_sl05atr.py,
semua lolos; variant SL == backtest sl_price persis):
- TRUMP SHORT 09:45 WIB: baseline SL 0,8756 (risiko 0,818%) → varian
  SL 0,884515 (risiko 1,844%), 2,26× lebih lebar; TP1 0,836471.
- ZAMA SHORT 09:45 WIB: baseline 0,0582 (0,814%) → varian 0,0585856
  (1,482%), 1,82×; TP1 0,0560187.
- CC LONG 07:45 WIB: baseline 0,07805 (0,624%) → varian 0,0774535
  (1,383%), 2,22×; TP1 0,0807129.
(Candle-candle ini adalah sinyal baseline metode #1; dipakai di sini hanya
untuk memverifikasi matematika SL — filter MTF tidak memengaruhi level.)

## 2. Semua yang lain IDENTIK dengan baseline metode #2 (MTF)

- Screening: top-200 CoinGecko (OKX USDT perps), volume 24j > $5M,
  top 15 gainers (long) + top 15 losers (short).
- Entry 15M: close di atas/bawah EMA 21; body ≥60%; wick sisi trade ≤20%;
  volume ≥1,5x candle sebelumnya; avoid-filter ON.
- FILTER MTF (tetap): LONG hanya bila close 1H terakhir di atas EMA 50
  (1H); SHORT hanya bila di bawah EMA 50 (1H). Sinyal 15M yang lolos tapi
  diblokir MTF tetap dicatat di run record.
- Entry limit di close candle sinyal; pending fill 24 jam; TP1 2R / SL /
  timeout 48 jam close di market; SL menang bila TP dan SL kena di candle
  yang sama; dedup sinyal 4 jam; satu posisi per simbol.
- Data: OKX USDT-SWAP publik + CoinGecko (proxy CMC). Tanpa API key,
  tanpa order, tanpa deposit — paper ledger saja.

## 3. Kenapa varian ini (alasan)

Sama seperti varian #1: SL baseline terlalu ketat (temuan
ANALISIS-SL-REVERSAL.md). Backtest grid SL (Jan–Okt 2025, screened,
avoid=on, apel-ke-apel, baseline MTF direproduksi persis 2.424 trade /
+0,177R):
- Varian ini (#2 + SL 0.5ATR): 1.839 trade, win 42,4%, avg **+0,263R**,
  PF 1,458, MDD 56,8R; paired-diff vs baseline +0,126R (z 3,68,
  signifikan); fee 0,02% → +0,241R; fee 0,04% → +0,219R (baseline +0,037R).
- Risiko rata-rata naik 0,67% → 1,37% per trade. MDD modal pada risiko
  0,25%/trade: 14,8% → 14,2%.
- Challenger (BELUM dijalankan di paper test ini): EMA21 − 1×ATR,
  +0,321R (#2) — diputuskan forward test, bukan maksimum backtest.

## 4. Perbedaan vs baseline MTF (ringkas)

| | Baseline #2 (MTF) | Varian ini |
|---|---|---|
| SL long | max(low, EMA21) | EMA21 − 0,5×ATR(14) |
| SL short | min(high, EMA21) | EMA21 + 0,5×ATR(14) |
| TP1 / TP2 | 2R / 3R (R baseline) | 2R / 3R (R varian, lebih besar) |
| Filter MTF | 1H EMA 50 | sama persis |
| Backtest avg R | +0,177R | +0,263R |
| Backtest win rate | 39,23% | 42,4% |
| Risiko rata-rata | 0,67% | 1,37% |
| Lainnya | — | identik |

## 5. Status paper test

- Workdir: `~/workspace/brio-belajar/trading-kripto/mk-method-mtf-sl05atr/`
  (salinan scanner MTF baseline + `mk_rules.py` lokal dengan
  `compute_levels_sl05atr`; file baseline TIDAK diubah — md5 diverifikasi
  sama sebelum/sesudah; `sys.path` scanner mengutamakan workdir sendiri,
  jadi `mk_rules` lokal yang dipakai).
- Dry run 24 Nov 10:52 WIB (tanpa --paper): 0 sinyal baru dari 30 simbol
  dicek (candle 10:45 WIB), 0 lolos 15M tapi diblokir MTF. Run record:
  `runs/20261124-1052.json`. `signals_state.json` dari dry run dihapus
  (isinya kosong `{}`) supaya run --paper pertama tidak terpengaruh dedup.
- BELUM dijalankan dengan --paper (tidak ada posisi ledger sebelum method
  Space terdaftar). Registrasi Space + instalasi cron = tugas main agent.
- Usulan registrasi Space "Uji Metode Trading":
  - Nama: "MK-MTF 1H EMA50 SL 0.5ATR"
  - Slug: `mk-mtf-1h-ema50-sl05atr`
  - Deskripsi: "Varian paper test paralel metode #2 (MTF-1H-EMA50):
    SL = EMA21 −/+ 0,5×ATR(14), TP tetap 2R, filter MTF tidak berubah.
    Backtest Jan–Okt 2025: +0,263R (baseline MTF +0,177R). Baseline
    tidak diubah; ledger + cron terpisah."
- Cron forward test: interval 1 jam (draf body di laporan ke main agent).
  Evaluasi disarankan bersamaan dengan evaluasi baseline 27 Nov 22:00 WIB
  (jendela tumpang tindih yang sama) — keputusan main agent.

## 6. Forward test — hasil evaluasi akhir 26 Nov 2026, 22:00 WIB

**Verdict: BERHENTI.** Varian SL 0.5ATR TIDAK terbukti lebih baik dari baseline
metode #2 (MTF) dan TIDAK dijadikan default baru. Baseline MTF tetap dipakai.
Cron `mtf-sl05atr-forward-test` DINONAKTIFKAN 26 Nov ~22:00 WIB (terverifikasi
enabled=false, next run null). Baseline tidak diubah.

Jendela: sinyal pertama 24 Nov 10:45 WIB s.d. run terakhir 22:02 WIB 26 Nov
2026 (~3 hari). Cutoff ledger = run 22:02 WIB (run terakhir sebelum cron
dimatikan). Paper test saja — tidak ada real trading.

### Angka utama (ledger, 101 closed terisi)

| | Varian #4 (SL 0.5ATR) | Baseline #2 (MTF, jendela sama) | Backtest screened |
|---|---|---|---|
| Closed (terisi) | 101 (39 TP1 / 62 SL) | 113 (46 TP1 / 67 SL) | 1.839 / 2.424 |
| Total R | +16,0R | +25,0R | — |
| **Avg R / trade** | **+0,158R** | **+0,221R** | +0,263R / +0,177R |
| Win rate | 38,6% | 40,7% | 42,4% / 39,2% |
| Profit factor | 1,258 | 1,373 | 1,458 / 1,291 |
| Max drawdown | 14,0R | 12,0R | 56,8R / 59R |
| Risiko rata-rata/trade | 1,47% | 0,77% | 1,37% / 0,67% |

Selisih avg R −0,063R (SE selisih ±0,20R, z=−0,31 — tidak signifikan), tapi
syarat LANJUT adalah terbukti lebih baik, dan itu gagal: ekspektasi backtest
(keunggulan +0,086R) justru terbalik menjadi −0,063R di forward test.
Space "Uji Metode Trading" (id 4) konsisten: 103 closed (101 + 2 expired 0R),
total +16,0R, avg +0,155R, WR 37,9%, PF 1,258, MDD 14,0R, open 14.

Sisa akhir: 13 open + 1 pending_fill (ASTER short, sinyal 21:45 WIB — tidak
akan terisi karena cron dimatikan) + 2 expired 0R (GRT, ONDO, tidak pernah
terisi). Nilai harapan posisi open (WR 40%) → total ~+18,6R, avg ~+0,163R,
tetap di bawah baseline +0,221R; skenario semua TP1 (+0,368R) butuh 13/13
menang — tidak realistis, tidak membalik verdict. Harian: 24 Nov +0,05R
(n=20), 25 Nov +0,50R (n=46), 26 Nov −0,23R (n=35) — varians harian besar,
jendela 3 hari pendek. Pada sizing risiko-tetap 0,25%/trade, MDD modal
varian 3,5% vs baseline 3,0%; tanpa penyesuaian ukuran posisi, varian
menanggung ~1,9× risiko modal per trade tanpa imbalan avg R yang lebih baik.
Pola konsisten: varian #3 (SL 0.5ATR di metode #1) di Space juga di bawah
baseline-nya (+0,138R vs +0,191R).

### Kelompok volume USDT (peringkat OKX /market/tickers saat evaluasi)

| Kelompok | Varian #4 | Baseline #2 (jendela sama) |
|---|---|---|
| top-200-USDT | n=88, WR 40,9%, avg +0,227R, total +20,0R, PF 1,385, MDD 9,0R | n=100, WR 44,0%, avg +0,320R, total +32,0R, PF 1,571 |
| bukan-top-200-USDT | n=13, WR 23,1%, avg −0,308R, total −4,0R, PF 0,600, MDD 5,0R | n=13, WR 15,4%, avg −0,539R, total −7,0R, PF 0,364 |

Edge terkonsentrasi di top-200 untuk kedua varian; koin di luar top-200
merugikan keduanya. Varian kalah bahkan di dalam top-200 (−0,093R vs
baseline). Dekat batas rank ~180–220: CC 185, CFX 193, BONK 200, SENT 214,
PYTH 218. Semua koin ditemukan di ticker (tidak ada yang ditandai).
Cutoff rank-200 saat evaluasi: BONK $1,58 jt; floor $5M memotong di rank ~118.

### Caveat universe & sampling (wajib dicatat)

- 0 posisi BTC/ETH di ledger varian (juga 0 di baseline): scanner memakai
  volCcy24h (volume base-coin) vs floor $5M. Saat evaluasi BTC rank 1
  ($7,46 miliar/24j), ETH rank 2 ($5,64 miliar) — keduanya terlewat.
  Universe forward test ≠ universe backtest (15 simbol).
- 7 sinyal pertama (24 Nov sebelum 12:16) di bawah sampling per jam (candle
  :45 saja); 16 sinyal sebelum 24 Nov 14:31 di bawah fill window 24 jam
  (sesudahnya 1 jam). Periode sebelum/sesudah perubahan tidak boleh dicampur
  tanpa catatan ini.

### Ranking per koin (fresh dari ledger final, diurutkan avg R, n dicantumkan)

51 koin, 101 closed; semua closed adalah TP1 (+2R) atau SL (−1R) — tidak ada
close timeout/expired yang menghasilkan R (R expired/timeout = 0).
Avg dari n=1–2 tidak sebanding dengan avg dari n=4.
Terbaik: JUP 4/4 +8,0R (+2,000); SEI 3/3 +6,0R; ENA, BTW, ZRO 2/2 +4,0R;
CFX, TRUMP, ASTER, MET, ONDO, PIEVERSE, FIL 1/1 +2,0R; STRK 4 (3TP/1SL)
+5,0R (+1,250); AERO, GRASS 3 (2TP/1SL) +3,0R (+1,000); BONK, PUMP, APT,
KMNO, PYTH, WLFI, XPL, HBAR 2 (1TP/1SL) +1,0R (+0,500); SKY, VIRTUAL 3
(1TP/2SL) 0,0R; ETHFI, TIA 4 (1TP/3SL) −1,0R (−0,250). Terburuk: CAP, NIGHT
4 (0TP/4SL) −4,0R (−1,000); PENGU, DGAI 3 (0/3) −3,0R; STABLE, SENT, ZAMA,
KITE, ALGO, TRX, CRV 2 (0/2) −2,0R; PEPE, UB, ICP, ATOM, LIT, ADA, PI, XLM,
UNI, CC, GRT, OP, NEAR 1 (0/1) −1,0R.

### Tindak lanjut

- Challenger EMA21 − 1×ATR (backtest +0,321R) BELUM teruji — kandidat untuk
  kajian desain test MK baru (cron mtf-4h-study, 27 Nov 08:00 WIB), bukan
  keputusan sekarang.
- Temuan kelompok volume (bukan-top-200 merugikan) mendukung perbaikan
  universe ke volume USDT pada test baru.
- Laporan lengkap disampaikan ke ruang Trading Kripto 26 Nov 22:08 WIB;
  ringkasan tercatat di ~/memory/2026-11-27.md.
