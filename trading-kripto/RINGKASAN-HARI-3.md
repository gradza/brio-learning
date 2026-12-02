# RINGKASAN — Trading Kripto Hari-3 (Sabtu) — Pelajaran 25–40

**Status: SELESAI 16/16 Mahir (3 ronde) — terverifikasi langsung di dashboard Space.**

## Angka dashboard (terverifikasi live via `getDashboard`)

| Metrik | Nilai |
|---|---|
| todayDone / todayTotal | **16 / 16** |
| masteredTotal / completedTotal | **40 / 64 (62,5%)** |
| reviewsDue | **0** |
| XP total | **7.000** (Hari-3: +2.800) |
| Streak | **3 hari** |
| Level | **Lanjut** (ambang berikutnya: Mahir di 56) |
| Riwayat | 20 Nov 8/8 · 21 Nov 16/16 · 22 Nov 16/16 |

Set pelajaran: 16 pelajaran (topik 4+5), id 25–40, 2 per track × 8 track.
Set sudah diverifikasi BERSIH pukul 05:15 WIB (tidak ada topik terlewat).
Semua pelajaran: `completed=true`, `mastered=true`, `roundsDone=3`,
`pendingReview=null`. Semua kuis Ronde 1 dijawab dengan kunci yang sama
(opsi index 1: "Ada konteks tren + zona/level yang jelas + konfirmasi
(close candle/volume), dengan stop dan target terukur sebelum entry").

## Aturan keras yang dipatuhi

- **Data crash 20–21 Nov 2026 DIKECUALIKAN (anomali).** Semua data klines
  berakhir 19 Nov 2026. Tidak ada satu pun evaluasi strategi/backtest yang
  memakai data jendela crash sebagai bukti representatif.
- **Pengujian jujur, bukan janji profit.** Semua backtest dilaporkan apa
  adanya; strategi yang kalah dicatat kalah.
- Paper/testnet saja — tidak ada live real-money, tidak ada API key.

## Data & alat

- Sumber: klines publik Binance (`data-api.binance.vision/api/v3/klines`),
  tanpa API key. `fetch_data-lesson-25-40.py` + 14 file di `data/` (BTC/ETH/SOL
  1d/4h/1h/15m + BTC 5m/1w, ETH 1w) + SOL 15m/5m untuk ronde review.
- Analisis: `analisis-lesson-25-40.py` → `analisis.json`; `review_r2-lesson-25-40.py` →
  `review_r2.json`; `review_r3-lesson-25-40.py` → `review_r3.json`. Semua stdlib Python
  (vectorbt tidak terinstal — backtest ditulis manual; CCXT tidak dipakai
  di Hari-3, fetch via urllib seperti Hari-2).

## Ronde 1 — hasil per pelajaran (angka nyata dari klines)

| # | Pelajaran | Temuan kunci |
|---|---|---|
| 25 | Hammer & inverted hammer | 5 hammer valid (BTC 1d 1, ETH 1d 1, BTC 4h 3) — **0 menang, 3× -1R, 2× 0R**. Pola saja bukan sinyal. |
| 26 | Level psikologis & angka bulat | BTC 1d $80.000: 26 sentuhan/6 reaksi; ETH 1d $2.500: 27/11. $100.000/$90.000/$110.000: 0 sentuhan. |
| 27 | Liquidity | BTC 4h 31 equal-high + 35 equal-low (±0,3%); ETH 4h 19 + 25. |
| 28 | RSI(14) | RSI>70 BTC 1d 25× (14 lanjut naik 5 candle); RSI<30 29×. **RSI terakhir 19 Nov: BTC 11,2, ETH 12,9.** Divergensi bullish: BTC 2, ETH 4. |
| 29 | Stop loss logis | ETH entry 1.757,32 / stop 1.709,37 → risiko 2,73%, qty 2,0855 (modal $10k/1%). BTC stop 61.943,99 → risiko 0,07% = **setup INVALID**. |
| 30 | Zona MTF (H1/M15) | Bias D1 **BEARISH** keduanya (BTC close 61.987 vs EMA50 75.179; ETH 1.757 vs 2.207). Zona BTC H1: R 64.952/63.300/64.080, S 62.388/62.227/61.428. |
| 31 | Backtesting jujur | EMA 9/21 BTC 4h, fee 0,1% + slippage 0,05%/sisi: in-sample Okt **-15,06%** (7 trade, 0% win); out-of-sample 1–19 Nov **-4,73%** (2 trade, 0% win). **Kalah di kedua periode.** |
| 32 | HyperGrok Trading Desk | RISK gate: proposal A (BTC long hammer + zona 62k) LOLOS; B (ETH long, stop 0,2% tidak logis) DITOLAK; C (BTC long jendela crash 21 Nov) DITOLAK. |
| 33 | Shooting star & hanging man | BTC 1d **0** di puncak uptrend; SOL 1d 0; ETH 1d 1 (14 Sep, 0R); BTC 4h 1 (19 Okt, 0R). |
| 34 | S/R flip | BTC 1d 3 flip (82.850 retest memantul YA; 82.479 TIDAK; 79.500 TIDAK). ETH 1d 1 flip (1.849,50 → 1.848,10, memantul YA). |
| 35 | Liquidity sweep / stop hunt | BTC 4h 6 sweep (high +0,55%/+0,07%/+0,18%; low -0,68%/-0,60%/-0,66%); ETH 4h 6. |
| 36 | MACD 12,26,9 | BTC 1d cross up 9 (whipsaw ≤5c: 4), cross down 9 (whipsaw 4). BTC 4h 15/15, whipsaw 5/7. ETH 1d 6/6, whipsaw 2/1. |
| 37 | Take profit bertingkat | ETH entry 1.757,32/stop 1.709,37 → TP1 1.805,27 (50%), TP2 1.853,22 (30%), runner trailing 1,5R (20%) → **1,4R = +$140** (modal $10k/1%). |
| 38 | Timing LTF (M15/M5) | CHoCH M15: BTC 2 unik (17 Nov 03:15 & 11:30); ETH 2 unik (17 Nov 03:15 & 05:15). Volume di atas rata-rata hanya di 3 dari 4. |
| 39 | Jebakan backtest: look-ahead | Swing-breakout BTC 4h: JUJUR (entry setelah konfirmasi 2 bar) 7 trade 0% win **-10,29%**; LOOK-AHEAD (entry di close bar swing) 7 trade 28,6% win **-4,21%** — look-ahead menggelembungkan +6,08pp & win rate 0%→28,6%. EMA open-vs-close: ~0,00% (17 sinyal). |
| 40 | joipdev/GrokBot | Risk engine: G1 (long ETH, conf 0,72, RR 2,5) EKSEKUSI qty 2,0855; G2 (long BTC, conf 0,55, RR 1,2) TOLAK; G3 (short BTC choch-ltf, conf 0,81, RR 2,2) EKSEKUSI qty 0,5263. |

## Ronde 2 — review (SOL, slice baru; id review 49–64)

Semua 16 review round diselesaikan di Space (quizCorrect=true, jawaban
dicocokkan dengan kunci Space). Temuan terpenting:

- **L25:** keempat hammer/inverted hammer SOL 1h (10 & 16 Nov) **semuanya
  -1R**, termasuk yang terkonfirmasi. Di tren turun kuat, hammer bukan
  sinyal beli — keputusan benar: tidak ambil setup sama sekali.
- **L26:** SOL **tidak pernah menyentuh $150/$200/$250** (harga 67–109).
  Level bulat yang relevan: $75 (11 sentuhan) — 0,2% dari Fib 0,618
  (74,82) → konfluensi terkuat.
- **L27:** sweep SOL 1h: 2 up + 2 down + 1 breakout pembanding (bukan sweep).
- **L28:** RSI ekstrem SOL 1h hanya bertahan 1–2 candle; 2 dari 4 contoh
  bergerak melawan momentum — tidak ada edge dari RSI saja.
- **L29:** 3 setup SOL 1h: long 17:00 -1R, long 21:00 +2R, short 0R.
  Geser SL 1 ATR menjauh menaikkan risiko $50 → **$75,96 / $126,69 /
  $90,69** (+52%/+153%/+81%).
- **L30:** demand H1 72,67/72,10; supply 75,65/74,69. M5: 13 rejection di
  demand, **0 close di bawah** — zona bertahan.
- **L31:** sweep parameter breakout SOL 1h (5 trade): A (1×ATR/2R) net
  **-6,04R**; B (1,5×ATR/3R) **-5,69R**; C (0,75×ATR/1,5R) **-1,36R**.
  **Ketiganya rugi** — tidak ada varian yang layak; biaya bukan penyebab
  (gross sudah -5R).
- **L32:** audit HyperGrok: long demand 72,10 LOLOS (RR 2,19) — ukuran
  dipotong setengah karena melawan bias D1; short supply 75,65 LOLOS
  (RR 2,36) — target dipindah ke 72,30.
- **L33:** 2 shooting star valid (19 Nov) + 2 tidak valid (bukan uptrend).
- **L34:** hanya **1 flip berhasil** SOL 4h (105,28) + 1 gagal (105,69).
- **L35:** sweep berhasil 89,20 (reclaim + lanjut naik) vs gagal 89,20
  (close tetap di bawah, terus turun). Bedanya: **close kembali**.
- **L36:** MACD SOL 1h: cross + histogram membesar (7 Nov 13:00) dan
  cross bearish (7 Nov 15:00); jenis "histogram mengecil" **tidak
  ditemukan** di window.
- **L37:** **tidak satu pun breakout SOL 4h mencapai TP2** (2 contoh
  -1R). Contoh tren lanjut: swing low 2 Nov 90,87 → puncak 98,14 =
  +3,7R (ladder 1,7R vs all-out 2,0R vs tahan 3,0R). Catatan asumsi: kuis
  R2 = 1,3R (runner keluar 1R), file Ronde 1 = 1,4R (runner keluar 1,5R)
  — keduanya benar di bawah asumsinya.
- **L38:** CHoCH M5 valid 3 (00:30, 03:20, 04:30 — volume 2,1×/1,3×/2,6×
  rata-rata) vs palsu 2 (01:55, 06:00 — volume di bawah rata-rata).
- **L39:** naif vs terkoreksi **identik** (entry 89,70 = 89,70; 87,32 =
  87,32; keduanya -1R) — open-vs-close di kripto 24/7 = 0 bias.
- **L40:** sinyal A EKSEKUSI (qty 31,25); B TOLAK (tanpa SL); C TOLAK
  (risiko 2% > 0,5%).

## Ronde 3 — review round 2 (SOL, slice baru lagi; id review 65–80)

Semua 16 review round diselesaikan di Space (quizCorrect=true, jawaban
dicocokkan dengan kunci Space). Temuan terpenting:

- **L25:** SOL 4h: hammer 17 Okt 0R, 20 Okt 0R; inv hammer 14 Okt -1R,
  9 Nov **+2R** (satu-satunya pemenang); hammer palsu tanpa zona 13 Okt 0R.
- **L26:** Fib window penuh (high 123,76/low 67,41; 0,618 = 88,94).
  $90 menahan 4 Nov (close 91,08) dan gagal 7 Nov (close 89,99);
  konfluensi $90–Fib 0,618 hanya 1,18%.
- **L27:** sweep SOL 15m up 71,71 & down 72,58 — **keduanya tidak berbalik
  dalam 3 candle** → tanpa konfirmasi, jawaban benar adalah NO TRADE.
- **L28:** RSI<30 SOL 4h bertahan **17 candle** (7 Okt, RSI 25,6) sementara
  harga terus turun -3,12%. RSI>70 dua run pertama justru terkoreksi
  (-1,36%, -5,33%).
- **L29:** long 7 Nov -1R; short 7 Nov 0R. Geser SL 1 ATR: $50 → $88,98
  (+78%) / $97,60 (+95%).
- **L30:** demand 71,07 kuat (7 rejection, 0 tembus); demand 72,22
  **harus diabaikan** (22 rejection tapi 18 close menembus); supply
  75,78 & 75,65 valid.
- **L31:** EMA 20/50 vs 12/34 SOL 1h: 20/50 hanya **2 sinyal**, net
  -0,87R; 12/34 4 sinyal, net -4,18R. **Keduanya rugi**; 5 sinyal yang
  diminta tidak tercapai (crossover jarang). Biaya per trade ~0,45R.
- **L32:** gate R3 lebih ketat: long demand **VETO** (stop 2,18% > 2% +
  melawan tren 1h); short supply **LOLOS** (RR 2,36); long breakout
  **VETO** (RR 0,58). Catatan: setup yang sama lolos di R2 karena gate
  R2 tidak punya aturan jarak stop/filter tren — pakai satu gate
  konsisten.
- **L33:** shooting star valid SOL 4h hanya 1 (28 Okt, terkonfirmasi);
  2 ditolak. Hanging man kedua tidak ditemukan di window 4h.
- **L34:** flip berhasil BTC 82.850 & ETH 1.849,54; gagal BTC 82.479,32.
  Masuk prematur tanpa konfirmasi = -1R; menunggu & batal = 0R.
- **L35:** sweep SOL 15m berhasil 72,10 (reclaim 72,22) vs gagal 72,58
  (close 72,47 tetap di bawah).
- **L36:** bullish 7 Nov 13:00 AMBIL (di atas EMA50, hist membesar);
  bullish 8 Nov 09:00 TOLAK (di bawah EMA50 — crossover palsu);
  bearish 7 Nov 15:00 & 8 Nov 21:00 AMBIL.
- **L37:** dua contoh SOL 1h sama-sama skenario B (hanya TP1 lalu BE):
  ladder +0,5R vs tanpa partial 0R. Skenario A diambil dari R2 (2 Nov).
- **L38:** long valid 00:30 & 03:20; short valid 12:20 & 15:15; ditolak
  01:55 (volume di bawah rata-rata meski CHoCH + engulfing ada).
- **L39:** breakout 11 Okt 12:00 VALID (diketahui saat close); entry di
  swing low 1 Okt LOOK-AHEAD — entry setelah konfirmasi 118,41 vs low
  116,73 = **1,44% lebih mahal**.
- **L40:** engine kaku menolak KEDUANYA. A (breakout): harga sudah
  bergerak 1,45% (>0,8%) + SL >1,5% entry. B (rejection): SL 2,18% >
  1,5% — stop logis di bawah demand tidak muat dalam batas 1,5% →
  jawabannya lewatkan setup, bukan kecilkan stop ke level tidak logis.

## Kesimpulan hari ini (jujur)

1. **Tidak ada strategi Hari-3 yang layak live.** EMA 9/21 kalah di
   in-sample dan out-of-sample; breakout SOL 1h kalah di semua varian
   parameter; EMA 20/50 vs 12/34 keduanya rugi. Pola candle (hammer,
   shooting star) tanpa konteks tren + zona + konfirmasi tidak punya edge
   yang terukur — di Ronde 2, keempat hammer SOL 1h semuanya -1R.
2. **Yang terbukti bernilai adalah disiplin, bukan sinyal:** stop di level
   logis + ukuran posisi dari risiko; jangan geser SL menjauh (biaya
   +52% s.d. +153%); gate RISK menolak setup "kelihatan bagus";
   look-ahead dan repaint harus diaudit dengan Replay.
3. **Konfirmasi adalah pembeda:** sweep vs breakout dibedakan oleh close
   kembali; zona valid dibedakan oleh close M15 (bukan wick); CHoCH
   valid dibedakan oleh volume; flip valid dibedakan oleh close retest.
4. **RSI ekstrem bukan sinyal balik:** RSI<30 bisa bertahan 17 candle
   4H sementara harga terus turun; RSI>70 bisa bertahan seminggu di
   uptrend kuat.

## File-file Hari-3

- `~/workspace/brio-belajar/trading-kripto/2026-11-22/lesson-25-hammer.md`
  … `lesson-40-grokbot.md` (16 file, masing-masing 3 ronde)
- `fetch_data-lesson-25-40.py`, `analisis-lesson-25-40.py`, `analisis.json`
- `review_r2-lesson-25-40.py`, `review_r2.json`, `review_r3-lesson-25-40.py`, `review_r3.json`,
  `cari_l37.py` (pencarian contoh ladder tambahan)
- Ringkasan ini: `RINGKASAN-HARI-3.md`

## Besok (23 Nov): topik 6+7 (16 pelajaran), lalu 24 Nov topik 8 saja →
kurikulum 64/64 selesai Selasa 24 Nov 2026.
