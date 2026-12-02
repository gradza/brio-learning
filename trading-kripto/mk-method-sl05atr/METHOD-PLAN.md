# METHOD-PLAN — MK-Method varian SL 0.5ATR (paper test paralel)

Per 24 Nov 2026. Perintah Melatix 24 Nov 10:49 WIB: "Jalankan paralel
sekarang" (menjawab tawaran backtest varian SL). Varian ini = metode #1
(mkbijaksana EMA 21 15M) dengan SATU perubahan: aturan SL.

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

Contoh verifikasi pada candle sinyal nyata 24 Nov (lihat /tmp/verify_sl05atr.py,
semua lolos; variant SL == backtest sl_price persis):
- TRUMP SHORT 09:45 WIB: baseline SL 0,8756 (risiko 0,818%) → varian
  SL 0,884515 (risiko 1,844%), 2,26× lebih lebar; TP1 0,836471.
- ZAMA SHORT 09:45 WIB: baseline 0,0582 (0,814%) → varian 0,0585856
  (1,482%), 1,82×; TP1 0,0560187.
- CC LONG 07:45 WIB: baseline 0,07805 (0,624%) → varian 0,0774535
  (1,383%), 2,22×; TP1 0,0807129.

## 2. Semua yang lain IDENTIK dengan baseline metode #1

- Screening: top-200 CoinGecko (OKX USDT perps), volume 24j > $5M,
  top 15 gainers (long) + top 15 losers (short).
- Entry 15M: close di atas/bawah EMA 21; body ≥60%; wick sisi trade ≤20%;
  volume ≥1,5x candle sebelumnya; avoid-filter ON (range ≤ 2×ATR dan
  harga tidak >3% di luar EMA 21).
- Entry limit di close candle sinyal; pending fill 24 jam; TP1 2R / SL /
  timeout 48 jam close di market; SL menang bila TP dan SL kena di candle
  yang sama; dedup sinyal 4 jam; satu posisi per simbol.
- Data: OKX USDT-SWAP publik + CoinGecko (proxy CMC). Tanpa API key,
  tanpa order, tanpa deposit — paper ledger saja.

## 3. Kenapa varian ini (alasan)

Temuan ANALISIS-SL-REVERSAL.md: SL baseline (max(low candle, EMA21))
terlalu ketat — median risiko 0,5%; 3 dari 4 trade SL nyata forward test
risikonya cuma 0,05–0,13%. Noise satu candle 15M sudah cukup membunuh
trade. Backtest grid SL (Jan–Okt 2025, screened, avoid=on, apel-ke-apel,
baseline direproduksi persis 3.845 trade / +0,162R):
- Varian ini: 2.941 trade, win 43,3%, avg **+0,292R**, PF 1,516,
  MDD 68,7R; paired-diff vs baseline +0,161R (z 5,99, signifikan);
  fee 0,02% → +0,265R; fee 0,04% → +0,237R (baseline −0,029R).
- Risiko rata-rata naik 0,62% → 1,19% per trade; trade 24% lebih sedikit;
  hold lebih lama. MDD modal pada risiko 0,25%/trade: 24,0% → 17,2%.
- Challenger (BELUM dijalankan di paper test ini): EMA21 − 1×ATR,
  +0,344R — diputuskan forward test, bukan maksimum backtest.

## 4. Perbedaan vs baseline (ringkas)

| | Baseline #1 | Varian ini |
|---|---|---|
| SL long | max(low, EMA21) | EMA21 − 0,5×ATR(14) |
| SL short | min(high, EMA21) | EMA21 + 0,5×ATR(14) |
| TP1 / TP2 | 2R / 3R (R baseline) | 2R / 3R (R varian, lebih besar) |
| Backtest avg R | +0,162R | +0,292R |
| Backtest win rate | 38,73% | 43,3% |
| Risiko rata-rata | 0,62% | 1,19% |
| Lainnya | — | identik |

## 5. Status paper test

- Workdir: `~/workspace/brio-belajar/trading-kripto/mk-method-sl05atr/`
  (salinan scanner baseline + `mk_rules.py` lokal dengan
  `compute_levels_sl05atr`; file baseline TIDAK diubah — md5 diverifikasi
  sama sebelum/sesudah).
- Dry run 24 Nov 10:52 WIB (tanpa --paper): 0 sinyal baru dari 30 simbol
  dicek (candle 10:45 WIB). Run record: `runs/20261124-1052.json`.
  `signals_state.json` dari dry run dihapus (isinya kosong `{}`) supaya
  run --paper pertama tidak terpengaruh dedup.
- BELUM dijalankan dengan --paper (tidak ada posisi ledger sebelum method
  Space terdaftar). Registrasi Space + instalasi cron = tugas main agent.
- Usulan registrasi Space "Uji Metode Trading":
  - Nama: "mkbijaksana — EMA 21 SL 0.5ATR (15M)"
  - Slug: `mkbijaksana-ema21-sl05atr-15m`
  - Deskripsi: "Varian paper test paralel metode #1: SL = EMA21 −/+ 0,5×ATR(14),
    TP tetap 2R. Backtest Jan–Okt 2025: +0,292R (baseline +0,162R). Baseline
    tidak diubah; ledger + cron terpisah."
- Cron forward test: interval 1 jam (draf body di laporan ke main agent).
  Evaluasi disarankan bersamaan dengan evaluasi baseline 27 Nov 22:00 WIB
  (jendela tumpang tindih yang sama) — keputusan main agent.

## 6. Forward test — EVALUASI AKHIR 26 Nov 2026 22:00 WIB

Cutoff: run scanner 22:01 WIB (ledger mtime 22:02 WIB; stabil sampai
22:06 WIB). Jendela: 24 Nov 10:55 – 26 Nov 22:01 WIB (~3 hari).
Paper test saja; tidak ada real trading.

### Hasil
- Total 159 posisi: **140 closed**, 16 open, 2 expired (tidak pernah fill).
- Win 52 / loss 88 → **WR 37,14%**; **total +16,00R; avg +0,1143R/trade;
  PF 1,1818; MDD 13,00R**.
- Semua close biner: 52× TP1 (+2R = +104R), 88× SL (−1R = −88R);
  **0 close timeout** (R timeout = 0).
- Space "Uji Metode Trading" id 3 tertinggal satu run (138 closed /
  19 open, total +18,9997R, state 21:47 WIB) — Space menghitung 2 posisi
  expired sebagai 1 closed + 1 open; ledger adalah sumber kebenaran.

### vs baseline #1, jendela SAMA (sinyal ≥ 24 Nov 10:45 WIB)
- Baseline #1: 147 closed, WR 38,10%, total +21,00R, **avg +0,1429R**,
  PF 1,2308, MDD 16,00R.
- Varian lebih buruk di avg R (−0,029R), WR (−0,96 pp), PF (−0,049);
  hanya MDD lebih baik (13R vs 16R).
- Uji berpasangan 135 sinyal yang sama-sama close di kedua varian:
  selisih rata-rata **tepat 0,000R** (111 identik; 12× +3R untuk varian,
  12× −3R untuk varian). Selisih total +5R berasal dari trade non-umum —
  efek hunian slot: varian 16 posisi open vs baseline 3 (SL/TP lebih
  lebar → posisi lebih lama selesai → sinyal baru di simbol sama terblokir).

### vs backtest screened varian SL 0.5ATR
- Backtest (Jan–Okt 2025): win ~43,3%, avg +0,292R, PF 1,516.
  Forward test: 37,14%, +0,114R, PF 1,18 — jauh di bawah di ketiga
  metrik, sementara baseline forward test (+0,143R) mereproduksi
  backtest baseline-nya (+0,162R) dengan cukup baik. Edge backtest
  varian tidak terbawa ke forward test.

### Ranking per koin (fresh dari ledger final, urut avg R)
- Terbaik (n≥3): JUP 4/4 TP avg +2,00R; SEI 3/3 TP +2,00R;
  STRK 4TP/1SL +1,40R (n=5). Avg +2,00R dengan n=1–2 tidak sebanding
  dengan avg dari n besar — lihat n di tiap baris.
- Terburuk: NIGHT 0/6 avg −1,00R; ZAMA, KITE, PI, PENGU, POL, UNI,
  DGAI 0/3 avg −1,00R. 60 koin diperdagangkan, mayoritas n=1–3.
- Ranking lengkap ada di log memori 2026-11-27.

### Kelompok volume USDT (ticker OKX ~22:03 WIB; vol = volCcy24h × last)
- **Top-200-USDT: 116 closed, WR 38,8%, avg +0,1638R, total +19R,
  PF 1,2676.**
- **Bukan-top-200-USDT: 24 closed, WR 29,2%, avg −0,1250R, total −3R,
  PF 0,8235.** Edge terkonsentrasi di top-200.
- Dekat batas: BONK 199, CC 186, CFX 193, POL 202, PYTH 218, SENT 215.
  Peringkat diukur saat evaluasi, bukan saat sinyal.
- BTC (rank 1) dan ETH (rank 2) 0 posisi — terkonfirmasi TERKECUALI
  dari watchlist selama seluruh test pertama (bug volCcy24h vs floor
  $5M). Universe forward test ≠ universe backtest (15 simbol).

### VERDICT: BERHENTI
Varian tidak terbukti lebih baik dari baseline (avg R, WR, PF semua
lebih rendah; uji berpasangan sinyal identik = 0,000R). **Jangan jadikan
default baru; baseline #1 tetap default.** Cron
`mk-sl05atr-forward-test` dinonaktifkan 26 Nov 22:0x WIB (sudah nonaktif
saat dicek, run terakhir 22:04 WIB sukses; `cron.update enabled=false`
dijalankan untuk mengunci status). Angka forward test bruto (belum fee).
Sinyal untuk kajian test MK baru (27 Nov 08:00 WIB): pertimbangkan
universe top-200 volume USDT + challenger EMA21−1×ATR (backtest
+0,344R) — keputusan Melatix, bukan otomatis.
