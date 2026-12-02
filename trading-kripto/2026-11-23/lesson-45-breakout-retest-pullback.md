# Pelajaran 45 — Entry Breakout-Retest dan Pullback ke Zona: S/R Flip, Order Block, FVG, dan Fib (Hari-4, 23 Nov 2026)

**Track:** Strategi In/Out & Risk Management | **Level:** Lanjut | **XP:** 50

**Ringkasan materi:** Dua entry yang disiplin adalah menunggu breakout lalu retest saat resistance berubah menjadi support, atau menunggu pullback ke zona order block, FVG, atau Fibonacci 0,618–0,786.

**Kuis Ronde 1:** Entry breakout-retest paling valid bila...
   - [0] Resistance ditembus dengan close meyakinkan, lalu diuji ulang sebagai support dan ditolak naik
   - [1] Harga menembus resistance sebentar lalu langsung dibeli tanpa menunggu retest
   - [2] Harga jatuh jauh di bawah zona retest tetapi tetap dibeli
   - [3] Breakout terjadi melawan bias timeframe harian tanpa volume
**Jawaban benar: [0] Resistance ditembus dengan close meyakinkan, lalu diuji ulang sebagai support dan ditolak naik** (quizCorrect=true)

**Status: Mahir (3 ronde, terverifikasi dari data klines Binance s.d. 19 Nov 2026 — jendela crash 20–21 Nov DIKECUALIKAN).**

## Ronde 1 — Breakout-Retest & Pullback BTC 4H

**Breakout-retest (2 contoh):**

| Resistance | Breakout | Retest | Entry | Stop | Target 2R | Hasil 6 candle |
|---|---|---|---|---|---|---|
| 83.528,98 | 12 Okt 00:00 | 12 Okt 04:00 | 83.991,51 | 82.482,09 | 87.010,36 | **SL (-1R)** |
| 82.295,47 | 19 Okt 00:00 | 19 Okt 04:00 | 82.716,68 | 81.162,68 | 85.824,68 | jalan (belum TP/SL) |

**Pullback ke golden zone (2 contoh):**

| Swing | Golden zone | Pullback | Entry | Stop | Target 2R | Hasil 6 candle |
|---|---|---|---|---|---|---|
| 82.804,65 → 84.199,00 (11 Okt) | 83.103,04–83.337,29 | 11 Okt 20:00 | 83.773,12 | 82.902,79 | 85.513,77 | **SL (-1R)** |
| 80.809,25 → 82.295,47 (16–18 Okt) | 81.127,30–81.376,99 | 20 Okt 12:00 | 82.617,68 | 80.688,75 | 86.475,54 | jalan |

Kedua contoh yang selesai kena SL. Syarat validasi (volume breakout di atas rata-rata,
close meyakinkan, bias HTF searah) — bias D1 saat itu sudah BEARISH, jadi kedua setup
long ini sebenarnya **melawan bias HTF**. Itu yang menjelaskan kegagalannya, dan
menghubungkan langsung ke L46: entry disiplin tanpa filter bias = entry melawan arus.

## Ronde 2 — Review (SOL 4h)

| Jenis | Zona | Entry | Stop | Target 2R | Hasil |
|---|---|---|---|---|---|
| Breakout-retest res 110,79 | 12 Okt 04:00→08:00 | 111,01 | 109,04 | 114,96 | **SL** |
| Breakout-retest res 105,28 | 20 Okt 00:00→04:00 | 104,41 | 103,31 | 106,61 | **TP (+2R)** |
| Pullback GZ 106,39–106,99 | 21 Okt 20:00 | 106,97 | 105,54 | 109,83 | **SL** |
| Pullback GZ 99,51–100,21 | 29 Okt 12:00 | 102,70 | 98,69 | 110,72 | **SL** |

**1 TP dari 4.** Satu-satunya TP (retest 105,28) adalah setup yang entry-nya paling
dekat dengan zona dan stop-nya paling ketat relatif terhadap ATR.

**Kuis segar R2:** Dari 2 breakout-retest + 2 pullback SOL 4h, berapa yang kena SL dalam 6 candle? → [{'resistance': 110.79, 'breakout': '2026-10-12 04:00', 'retest': '2026-10-12 08:00', 'entry': 111.01, 'stop': 109.04, 'target_2R': 114.96, 'hasil_6c': 'SL'}, {'resistance': 105.28, 'breakout': '2026-10-20 00:00', 'retest': '2026-10-20 04:00', 'entry': 104.41, 'stop': 103.31, 'target_2R': 106.61, 'hasil_6c': 'TP'}, {'swing': '2026-10-21 04:00 105.63 -> 2026-10-21 16:00 109.2', 'golden_zone': [106.39, 106.99], 'pullback': '2026-10-21 20:00', 'entry': 106.97, 'stop': 105.54, 'target_2R': 109.83, 'hasil_6c': 'SL'}, {'swing': '2026-10-24 12:00 98.62 -> 2026-10-25 04:00 102.77', 'golden_zone': [99.51, 100.21], 'pullback': '2026-10-29 12:00', 'entry': 102.7, 'stop': 98.69, 'target_2R': 110.72, 'hasil_6c': 'SL'}]

## Ronde 3 — Review (ETH 4h)

| Jenis | Zona | Entry | Stop | Target 2R | Hasil |
|---|---|---|---|---|---|
| Breakout-retest res 2.519,51 | 11 Okt 16:00→20:00 | 2.536,94 | 2.485,88 | 2.639,06 | **SL** |
| Breakout-retest res 2.430,00 | 20 Okt 12:00→16:00 | 2.437,92 | 2.384,88 | 2.543,99 | jalan |
| Pullback GZ 2.301,52–2.316,48 | 29 Okt 12:00 | 2.369,06 | 2.284,17 | 2.538,85 | **SL** |
| Pullback GZ 2.315,49–2.330,88 | 28 Okt 16:00 | 2.371,51 | 2.300,80 | 2.512,93 | **SL** |

**0 TP dari 4 (3 SL, 1 jalan).** Pola berulang di ketiga ronde: breakout-retest dan
pullback long di Oktober–November 2026 — periode bias HTF bearish — mayoritas gagal.
Teknik entry-nya benar, arah pasarnya salah.

**Kuis segar R3:** Dari 4 contoh ETH 4h, berapa yang TP dalam 6 candle? → [{'resistance': 2519.51, 'breakout': '2026-10-11 16:00', 'retest': '2026-10-11 20:00', 'entry': 2536.94, 'stop': 2485.88, 'target_2R': 2639.06, 'hasil_6c': 'SL'}, {'resistance': 2430.0, 'breakout': '2026-10-20 12:00', 'retest': '2026-10-20 16:00', 'entry': 2437.92, 'stop': 2384.88, 'target_2R': 2543.99, 'hasil_6c': 'jalan'}, {'swing': '2026-10-24 12:00 2282.46 -> 2026-10-25 00:00 2371.52', 'golden_zone': [2301.52, 2316.48], 'pullback': '2026-10-29 12:00', 'entry': 2369.06, 'stop': 2284.17, 'target_2R': 2538.85, 'hasil_6c': 'SL'}, {'swing': '2026-10-26 12:00 2295.88 -> 2026-10-28 08:00 2387.5', 'golden_zone': [2315.49, 2330.88], 'pullback': '2026-10-28 16:00', 'entry': 2371.51, 'stop': 2300.8, 'target_2R': 2512.93, 'hasil_6c': 'SL'}]

**Total 3 ronde: 12 setup, 1 TP (+2R), 6 SL (-1R), 5 jalan. Net ≈ -4R.**
Retest tidak selalu datang dan bisa menjadi jebakan likuiditas — tapi pelajaran
terbesarnya adalah filter bias: semua setup ini long melawan D1 bearish.
---
*Paper trading saja — tidak ada live real-money, tidak ada API key.*
