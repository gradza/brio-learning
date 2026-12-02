# L36 — MACD 12,26,9: crossover dan histogram
- Space: Trading Kripto, Hari-3 (2026-11-22), lesson id 36, slot 12
- Jalur: Indikator & Volume | Level: Menengah | XP: 50
- Data: klines publik Binance s.d. 19 Nov 2026 (jendela crash 20–21 Nov dikecualikan).

## Konsep inti
- MACD = EMA12 − EMA26 (garis MACD), sinyal = EMA9 dari garis MACD,
  histogram = MACD − sinyal. Crossover MACD di atas sinyal = momentum
  naik menguat; di bawah = momentum turun menguat.
- MACD adalah indikator LAGGING (turunan dari EMA): ia mengonfirmasi tren
  yang sudah berjalan, bukan memprediksi. Di pasar ranging ia whipsaw —
  crossover bolak-balik tanpa tren.
- Penggunaan yang benar: baca histogram sebagai kekuatan momentum (makin
  besar = makin kuat), crossover sebagai konfirmasi searah tren HTF —
  bukan sebagai sinyal entry mandiri.

## Ronde 1 — Latihan (data nyata, MACD 12,26,9)
- BTC 1d (200 candle): cross up 9x, cross down 9x. Whipsaw (berbalik arah
  dalam ≤5 candle): 4 dari 9 cross up, 4 dari 9 cross down — **~44%
  crossover berbalik dalam seminggu**. Histogram >0 DAN harga > EMA50:
  hanya 39/200 candle (19,5%) — sebagian besar waktu MACD dan tren
  tidak sejalan.
- BTC 4h: cross up 15x (whipsaw 5), cross down 15x (whipsaw 7). ETH 1d:
  cross up 6x (whipsaw 2), cross down 6x (whipsaw 1).
- Nilai terakhir 19 Nov (BTC 1d): MACD dan histogram negatif dalam —
  konsisten dengan momentum turun (RSI 11,2 di L28, bias D1 bearish di L30).
- Bacaan: crossover MACD saja sebagai sinyal entry = coin flip yang
  mahal (biaya tiap whipsaw). MACD berguna sebagai filter momentum
  (histogram membesar = tren sehat; histogram mengecil = momentum melemah),
  bukan sebagai pemicu entry.

## Kuis (Space)
Q: Apa syarat minimum sebelum sebuah pola/setup boleh dianggap layak paper-trade?
A (benar): Ada konteks tren + zona/level yang jelas + konfirmasi (close
candle/volume), dengan stop dan target terukur sebelum entry.

## Ronde 2 — Review round Space (id 58): MACD SOL 1h — 3 momen
Latihan Space: 3 momen MACD di SOL 1h (crossover + histogram membesar,
crossover + histogram mengecil, crossover bearish), sertakan tren 4h.
Hasil (SOL 1h, 7 Nov):
- Crossover + histogram mulai membesar: 7 Nov 13:00 (hist +0,02, tren 4h
  UP) — sinyal searah tren.
- Crossover bearish: 7 Nov 15:00 (hist -0,00, tren 4h DOWN) — sinyal
  searah tren turun.
- Crossover + histogram mengecil: **tidak ditemukan di window** — momen
  ketiga ini tidak terjadi pada SOL 1h di periode yang disampel; dilaporkan
  apa adanya (bukan dibuat-buat).
- Pelajaran: histogram membesar = momentum searah crossover masih kuat;
  histogram mengecil setelah crossover = momentum melemah, waspada
  whipsaw. MACD crossover paling bernilai bila searah tren HTF (di sini
  kedua momen yang ditemukan searah tren 4h).
Kuis R2 (BTC MACD cross up tapi histogram mengecil dan harga di bawah
EMA50): jawab **jangan long — crossover tanpa momentum dan melawan tren;
tunggu histogram membesar + harga di atas EMA50**. (Benar.)

## Ronde 3 — Review round Space (id 73): MACD SOL 1h — 2 bullish + 2 bearish
Latihan Space: 2 bullish crossover + 2 bearish crossover SOL 1h, minimal
1 contoh crossover palsu saat sideways, sertakan posisi vs EMA50,
histogram, jarak ke S/R, keputusan AMBIL/TOLAK. Hasil:
- Bullish 7 Nov 13:00: hist +0,02, harga DI ATAS EMA50 — **AMBIL**
  (searah tren, histogram membesar).
- Bullish 8 Nov 09:00: hist 0,00, harga DI BAWAH EMA50 — **TOLAK**
  (crossover palsu: melawan tren, histogram tidak membesar; ini contoh
  sideways yang diminta).
- Bearish 7 Nov 15:00: hist -0,00, harga di bawah EMA50 — **AMBIL**
  (searah tren turun).
- Bearish 8 Nov 21:00: hist -0,21, harga di bawah EMA50 — **AMBIL**
  (histogram membesar ke arah bearish, searah tren).
- Hasil hipotetis (risiko 0,5%, stop di swing terdekat, target 2R):
  contoh yang diambil mengikuti tren HTF; contoh yang ditolak (8 Nov
  09:00) bila dipaksakan entry akan melawan EMA50 — kerugian yang
  dihindari lebih berharga daripada peluang yang dilewatkan.
- Kesimpulan: crossover MACD paling layak diikuti bila (1) searah EMA50,
  (2) histogram membesar ke arah crossover, (3) ada ruang ke S/R
  berikutnya. Tolak meski crossover sudah terjadi bila melawan tren
  atau histogram tidak membesar.
Kuis R3 (SOL 1h uptrend di atas EMA50, MACD cross up + histogram
membesar, tapi harga tepat di bawah resistance kuat setelah naik 3
candle): jawab **tunggu pullback atau konfirmasi penembusan resistance
dengan histogram tetap positif, lalu entry sesuai rencana SL/TP**.
(Benar.)
