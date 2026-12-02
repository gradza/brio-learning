# L31 — Backtesting yang jujur: fee, slippage, dan funding ikut dihitung
- Space: Trading Kripto, Hari-3 (2026-11-22), lesson id 31, slot 7
- Jalur: Bot, Backtesting & Eksekusi | Level: Menengah | XP: 50
- Data: klines publik Binance s.d. 19 Nov 2026 (jendela crash 20–21 Nov dikecualikan).
- Tools: Python stdlib (tanpa vectorbt — tidak tersedia di VM ini; logika
  backtest ditulis manual dan hasilnya dapat direproduksi dari analisis-lesson-25-40.py).

## Konsep inti
- Backtest yang jujur menghitung SEMUA biaya: fee taker 0,1% per sisi
  (0,2% round-trip), slippage 0,05% per sisi, dan funding bila posisi
  bermalam di perpetual. Tanpa biaya, backtest adalah fiksi.
- Protokol: in-sample (latih/uji awal) → out-of-sample (data yang belum
  pernah dipakai) → walk-forward. Strategi yang hanya menang di in-sample
  = overfit, bukan edge.
- vectorbt / backtesting.py adalah tools untuk sweep parameter — tapi sweep
  yang luas tanpa validasi out-of-sample hanya mempercepat overfitting.

## Ronde 1 — Latihan (backtest nyata: EMA 9/21 crossover, BTC 4h, long-only)
Entry: close di atas EMA21 setelah cross; exit: cross berlawanan. Entry
di open bar berikut (jujur). Fee 0,1% + slippage 0,05% per sisi.
- In-sample 1–31 Okt 2026: 7 trade, winrate **0%**. Tanpa biaya: -13,25%.
  Dengan biaya: **-15,06%**. Biaya menambah kerugian 1,81 poin.
- Out-of-sample 1–19 Nov 2026: 2 trade, winrate **0%**. Tanpa biaya: -4,16%.
  Dengan biaya: **-4,73%**.
- **Hasil jujur: strategi ini KALAH di kedua periode, dengan maupun tanpa
  biaya.** Ini konsisten dengan temuan Hari-1/2: tujuh strategi Pine Script
  kanonis gagal out-of-sample setelah biaya. EMA crossover bukan edge —
  ia membeli terlambat di tren yang sudah berjalan dan menjual terlambat
  saat berbalik, dan di pasar ranging ia terpotong-potong (whipsaw).
- Yang dipelajari di sini BUKAN "EMA 9/21 jelek" — tapi cara menguji:
  biaya dihitung, in-sample dipisah dari out-of-sample, hasil dilaporkan
  apa adanya. Strategi yang kalah di backtest yang jujur = strategi yang
  TIDAK dipakai. Itu kemenangan metodologi, bukan kekalahan.

## Kuis (Space)
Q: Apa syarat minimum sebelum sebuah pola/setup boleh dianggap layak paper-trade?
A (benar): Ada konteks tren + zona/level yang jelas + konfirmasi (close
candle/volume), dengan stop dan target terukur sebelum entry.

## Ronde 2 — Review round Space (id 52): sweep parameter — jebakan puncak
Latihan Space: ambil strategi breakout SOL 1h, uji 3 set parameter
(ATR SL + R target), 5 trade terakhir, hitung net R setelah biaya
(fee 0,06% + 0,06%, slippage 0,10%, funding 0,01%/8 jam), bandingkan
dengan versi tanpa biaya. Hasil (5 breakout terakhir SOL 1h):
- Varian A (SL 1×ATR, target 2R): total net **-6,04R** (gross -5,0R;
  biaya -1,04R).
- Varian B (SL 1,5×ATR, target 3R): total net **-5,69R**.
- Varian C (SL 0,75×ATR, target 1,5R): total net **-1,36R** — "terbaik"
  tapi tetap rugi.
- Per trade: 4 dari 5 breakout berakhir -1R di semua varian; hanya 2
  trade yang mencapai target di varian C (+1,5R gross, +1,2R net).
  Biaya per trade 0,10–0,30R — **biaya bukan penyebab kekalahan** (gross
  sudah -5R); strategi breakout ini kalah karena win rate 20% dengan
  payoff yang tidak cukup. Tidak ada puncak parameter yang diisolasi di
  sini — justru tidak ada varian yang menang. Memilih varian C karena
  "paling tidak rugi" dari 5 trade adalah **overfitting**; butuh sampel
  ≥30 trade dan walk-forward sebelum satu varian pun dianggap layak.
Kuis R2 (BTC 4h, 3 set parameter, varian X paling untung karena 1 trade
besar dan sisanya rugi): jawab **itu jebakan puncak — varian X tidak
robust; pilih varian yang konsisten di semua periode, atau tolak ketiganya
bila tidak ada yang konsisten**. (Benar.)

## Ronde 3 — Review round Space (id 70): EMA 20/50 vs 12/34, kotor vs bersih
Latihan Space: strategi EMA crossover SOL 1h, 5 sinyal, hitung kotor vs
bersih (fee 0,06%+0,06%, slippage 0,05% per sisi, funding 0,01%/8 jam),
risiko 0,5%, lalu sweep manual EMA 20/50 vs EMA 12/34. Hasil jujur:
- EMA 20/50: hanya **2 sinyal** crossover di seluruh window SOL 1h
  (7 Nov 13:00 net -1,49R; 17 Nov 12:00 net +0,62R) → total net **-0,87R**.
- EMA 12/34: **4 sinyal** (7 Nov -1,49R; 11 Nov -5,31R; 17 Nov +2,17R;
  19 Nov +0,45R) → total net **-4,18R**.
- 5 sinyal yang diminta latihan **tidak tercapai** — crossover EMA 20/50
  jarang terjadi di window ini (2×), dan itu sendiri adalah data: strategi
  ini hampir tidak pernah memberi sinyal di SOL 1h Nov 2026.
- Biaya per trade 0,45–0,46R (fee+slippage+funding terhadap risiko 0,5%)
  — biaya MEMAKAN hampir setengah R per trade; di trade 11 Nov, biaya
  mengubah -4,85R gross menjadi -5,31R net.
- Kesimpulan: **pilih EMA 20/50** — bukan karena untung (keduanya rugi),
  melainkan karena lebih stabil (lebih sedikit trade, kerugian lebih
  kecil) — dan keputusan jujurnya adalah **tidak memakai keduanya** sampai
  ada bukti walk-forward yang positif. Memilih parameter "paling tidak
  rugi" dari 2–4 trade adalah overfitting.
Kuis R3 (Strategi A: 240 trade/bln, kotor +18%/bln, bersih -4%/bln;
Strategi B: 28 trade/bln, kotor +6%/bln, bersih +3,2%/bln, stabil di
parameter tetangga): jawab **pilih B — tetap profit setelah biaya, stabil
di parameter tetangga, lalu uji paper trading dengan biaya nyata**. (Benar.)
