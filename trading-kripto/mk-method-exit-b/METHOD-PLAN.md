# Metode #5 — mkbijaksana EMA 21 exit sinyal berlawanan (15M) [varian B]

Status: scanner dibangun + terverifikasi offline 24 Nov 2026. Belum terdaftar di
Space "Uji Metode Trading", belum ada cron forward test — keduanya kerjaan
main agent setelah build ini.

## Perintah & latar

- Melatix 24 Nov 14:34 WIB: exit sebaiknya berbasis tren, bukan RR tetap —
  kalau harga sudah balik arah, close walau belum mencapai TP 2R.
- Backtest exit berbasis tren selesai 24 Nov 14:45 WIB
  (`../mk-method/exit_variants_backtest.py`, seksi "Exit berbasis tren" di
  `../mk-method/BACKTEST-REPORT.md`): varian B satu-satunya kandidat forward
  test. Melatix menyetujui forward test paralel 24 Nov 14:54 WIB.
- Backtest (Jan–Okt 2025, screened, 15 simbol): 2.580 trade, win 34,3%,
  avg +0,615R, PF 2,079, MDD 128,4R, hold rata-rata 8,3 jam. Paired-diff vs
  SL-0.5ATR TP2R +0,303R (z 4,21, lolos koreksi Bonferroni); vs baseline
  +0,482R (z 6,60). Fee 0,04% round-trip → +0,556R. Median outcome −0,88R;
  winsorized (clip [−1,+10]R) +0,414R — kenaikan avg R sebagian besar datang
  dari winner tanpa cap (outlier +73R/+102,6R), bukan dari penyelamatan loser.
  Top-10 trade ≈ 25% total R. Arah (exit tren membantu) kemungkinan nyata,
  besarannya belum — makanya perlu forward test, bukan klaim.

## Aturan lengkap

1. **Screening (entry):** top-200 CoinGecko → OKX USDT perps; volume 24j >
   $5M; top 15 gainers (long) + top 15 losers (short). Sama persis dengan
   baseline.
2. **Entry:** candle 15M close di atas/bawah EMA21; body ≥60%; wick sisi
   trade ≤20%; volume ≥1,5x candle sebelumnya; avoid-filter ON (range >
   2x ATR(14) atau harga > 3% di luar EMA21 → tolak). Entry via limit order
   di harga close candle sinyal.
3. **SL = EMA21 − 0,5×ATR(14) (long) / EMA21 + 0,5×ATR(14) (short)**,
   ATR Wilder 15M. Tanpa floor/cap. Guard: skip sinyal bila risk ≤ 0 atau
   risk/entry < 0,00001. SL tetap aktif sebagai pengaman katastrofe.
4. **TANPA TP tetap.** Tidak ada TP1/TP2 di ledger maupun di Space
   (openposition dicatat tanpa tp_price).
5. **Exit reversal:** pada tiap candle 15M setelah fill, bila candle itu
   adalah sinyal entry berlawanan yang qualified — aturan entry lengkap
   (close di sisi berlawanan EMA21 + body/wick/volume + avoid ON), arah
   berlawanan, simbol sama — TANPA screening harian (simbol tidak harus
   masuk top-15, tanpa filter volume 24j). Exit price = close candle itu.
   Outcome R = (exit−entry)/risk (long) atau cerminannya (short),
   dibulatkan 4 desimal.
6. **Urutan cek per candle:** SL intra-candle dulu (SL menang seri), lalu
   exit sinyal berlawanan pada close candle itu.
7. **Timeout 48 jam:** close di harga pasar (close candle terakhir yang
   tersedia saat run).
8. **Pending fill:** limit = close sinyal; fill bila candle berikutnya
   low ≤ entry (long) / high ≥ entry (short). FILL_WINDOW_HOURS = 1
   (aturan Melatix 24 Nov 14:30 WIB — pending yang tidak kejemput dalam
   1 jam otomatis expired dan tidak dihitung di statistik).
9. **Dedup:** id posisi `{symbol}-{direction}-{signal_ts}`; sinyal yang sama
   tidak dicatat dua kali (plus `signals_state.json` jendela 4 jam untuk
   sinyal entry).
10. **close_reason di ledger:** `reversal_oppsig` (exit sinyal berlawanan),
    `sl`, `timeout_48h`. Pemetaan ke Space: `reversal_oppsig` →
    exit_reason `manual` (enum Space tidak punya "reversal"); `sl` → `sl`;
    `timeout_48h` → `expired`.

## Alasan tiap aturan

- **SL 0.5ATR (bukan baseline):** grid SL membuktikan SL baseline terlalu
  ketat (median risk 0,5%; 3 dari 4 trade SL nyata forward test mati karena
  noise 1 candle). SL 0.5ATR +0,292R vs baseline +0,162R.
- **Tanpa TP:** varian C (EMA21-cross ATAU TP2R) signifikan LEBIH BURUK
  dari SL-0.5ATR TP2R (−0,141R, z −7,46) — 69,6% trade yang di-close
  reversal ternyata kemudian menyentuh +2R. Kalau pakai exit tren, TP tetap
  harus dilepas, kalau tidak exit reversal hanya memotong winner.
- **Sinyal berlawanan evaluate-only (bukan screened):** varian Bs (sinyal
  berlawanan harus lolos screening juga) angkanya lebih tinggi (+0,921R)
  tapi rapuh — exit-nya hanya bekerja pada 10,8% trade dan profitnya
  didominasi 362 trade timeout (+7,6R rata-rata). Bs sebenarnya strategi
  "tahan 48 jam", bukan uji aturan exit. B memakai sinyal berlawanan apa
  adanya (49,9% trade keluar via reversal).
- **SL menang seri:** konservatif dan konsisten dengan semua backtest
  sebelumnya (SL dicek intra-candle sebelum exit berbasis close).
- **Fill window 1 jam:** perintah Melatix — pending lama berbahaya karena
  bisa kejemput setelah harga balik arah (kasus GRT 24 Nov, pending 2,5 jam
  dicoret manual 14:28 WIB).

## Perbedaan vs asumsi backtest (penting untuk evaluasi)

1. Backtest mengasumsikan entry ter-fill di close sinyal. Live: pending fill
   limit — posisi hanya "open" setelah harga menyentuh entry dalam 1 jam;
   bila tidak, expired (bukan trade, tidak dihitung di statistik).
2. Backtest mengevaluasi exit pada SETIAP candle setelah entry (j = i+1 …).
   Live: exit hanya dievaluasi pada candle SETELAH fill (dan setelah candle
   sinyal); candle fill sendiri tidak pernah jadi candle exit — bila candle
   fill itu sendiri adalah sinyal berlawanan, exit paling cepat di candle
   berikutnya. Konsekuensi: live bisa exit 1 candle lebih lambat dari
   backtest pada kasus itu.
3. Entry live hanya mengevaluasi candle terakhir yang sudah close per run —
   bila satu run cron terlewat, sinyal entry di candle itu hilang (itulah
   alasan kadens 15 menit). **Exit BERBEDA:** `paper_update` mengevaluasi
   ulang SEMUA candle setelah `fill_ts` dalam jendela 200 candle (~50 jam)
   pada setiap run, jadi satu run yang terlewat TIDAK menghilangkan sinyal
   exit — exit terdeteksi pada run berikutnya di candle yang sama (harga +
   timestamp sama). Pengecualian: jeda run > ~50 jam (jendela fetch habis)
   — tapi timeout 48 jam akan menutup posisi lebih dulu.
4. EMA/ATR live dihitung dari jendela 100–200 candle OKX terakhir,
   sedangkan backtest dari riwayat penuh Binance. Keduanya memakai fungsi
   `R.ema`/`R.atr` yang sama; selisih nilai di ujung jendela ~1e-8 relatif
   (peluruhan eksponensial). Verifikasi SL pada 3 candle nyata menunjukkan
   SL scanner == `sl_price` backtest persis (diff 0,00e+00) bila inputnya
   sama; selisih vs nilai tercatat 10:52 WIB hanya ~1e-6 (noise pergeseran
   jendela).
5. Data live: OKX USDT perps + CoinGecko top-200 (proxy CMC); backtest:
   klines Binance UM dari data.binance.vision. API Binance/Bybit
   geo-blocked dari VM.
6. `paper_stats` hanya menghitung status `closed`; `expired` (pending tak
   ter-fill) tidak dihitung — sama seperti varian lain.

## Verifikasi offline (24 Nov 2026, script `/tmp/verify_exitb.py`)

- **SL:** `compute_levels_sl05atr` == `sl_price('ema21-0.5atr')` persis
  (diff 0,00e+00) pada 3 candle sinyal nyata: TRUMP SHORT 09:45 WIB
  (SL 0.8845198423), ZAMA SHORT 09:45 WIB (0.05858539446), CC LONG 06:45 WIB
  (0.07745482043). Ketiganya lolos `R.evaluate`. Selisih vs nilai tercatat
  verifikasi build SL 10:52 WIB hanya ~1e-6 (noise jendela, lihat butir 4
  di atas). Koreksi: ringkasan harian sempat menulis "CC LONG 07:45" —
  yang benar **06:45 WIB** sesuai ledger (`CC-long-1795477500000`,
  entry 0.07854).
- **Exit:** `check_reversal_exit` menandai candle exit yang SAMA dengan
  backtest pada 3 trade varian B (BTC long entry_i 496→514, 528→531,
  560→587): tidak ada trigger sebelum exit_i; trigger tepat di exit_i;
  timestamp + harga close cocok; SL tidak kena sebelumnya. Outcome
  −0,345R / −0,7198R / −0,6501R cocok dengan JSON.
- `py_compile` lolos (`mk_method_scan.py` + `mk_rules.py`). md5 keempat
  scanner live tidak berubah.

## Yang masih harus dilakukan main agent

- Registrasi metode di Space "Uji Metode Trading". Nama yang diusulkan:
  **"mkbijaksana — EMA 21 exit sinyal berlawanan (15M)"**.
- Install cron forward-test 15 menit + cron evaluasi. Jendela evaluasi yang
  disarankan: **5–7 hari** (bukan 2–3 hari) karena hold rata-rata backtest
  8,3 jam.
- Cron worker: openposition TANPA `tp_price`; closeposition dengan pemetaan
  close_reason → exit_reason Space (`reversal_oppsig` → `manual`,
  `sl` → `sl`, `timeout_48h` → `expired`).

## DIHENTIKAN — keputusan Melatix 25 Nov 2026 ~02:50 WIB

- **Alasan:** win rate live nyaris 0 — 1 win dari 16 close (6,25%), total
  −11,64R. Kontras tajam dengan backtest (+0,615R/trade, win 34,3%).
  Melatix: "varian B winrate 0 stop saja ya. dicatat."
- **Angka akhir saat stop (run 02:46 WIB, 25 Nov):** 29 posisi total, 16
  closed, 13 open (tidak terselesaikan — scanner berhenti, posisi open
  dibiarkan apa adanya di ledger + Space), win 6,25%, total −11,64R,
  avg −0,728R. Satu-satunya win: STRK SHORT reversal +0,58R (00:16 WIB
  25 Nov). Reversal exit: 1.287 backtest vs live — dari 16 close, mayoritas
  SL −1R; exit reversal yang positif hampir tidak pernah terjadi live.
- **Yang dimatikan:** cron `mk-exitb-forward-test` (15 menit) dan cron
  evaluasi `mk-exitb-forward-test-eval` (1 Des 22:00 WIB) — keduanya
  di-disable 25 Nov ~02:51 WIB, scheduler reconciled. Evaluasi 1 Des
  TIDAK jadi jalan; keputusan BERHENTI sudah diambil langsung oleh Melatix.
- **Yang TIDAK berubah:** metode #1–#4 tetap jalan sampai evaluasi
  26 Nov 22:00 WIB. Backtest varian B tetap tercatat di atas sebagai
  referensi — yang gagal adalah performa live-nya, bukan perhitungannya.
- **Pelajaran:** exit tanpa TP mengandalkan winner tanpa cap (outlier
  +73R/+102,6R di backtest) yang tidak muncul dalam ~1 hari live; median
  outcome negatif di semua varian tanpa TP. Kalau exit tren diuji lagi,
  perlu jendela lebih panjang ATAU cap winner parsial — bukan tanpa TP murni.
