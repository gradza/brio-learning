# L57 — Pola Candlestick Tanpa Konteks Tren dan S/R Tidak Ada Artinya — Ronde 2

**Data:** kline Binance 15m nyata (resample 4H), ETH/USDT 4H Sep 2025, 180 candle 4H.
Tren = close vs EMA20. S/R = swing high/low 20 candle terakhir. Konfirmasi = arah close candle berikut.
Sumber: `~/workspace/brio-belajar/trading-kripto/mk-method/data/klines/ETHUSDT-15m-2025-*.zip`.

## Materi (inti)
Pola hammer/engulfing HANYA bermakna bila 3 syarat terpenuhi: (1) searah tren, (2) di support/resistance kuat,
(3) dikonfirmasi close candle berikutnya + volume. Pola melawan tren atau jauh dari S/R = noise.

## Latihan — 10 pola terdeteksi (programatis: lower wick ≥2x body, engulfing penuh)
| # | Waktu (UTC) | Pola | Close | Tren (vs EMA20) | S/R terdekat (jarak) | Vol relatif | Close berikut | Checklist 3 syarat | Verdict |
|---|---|---|---|---|---|---|---|---|---|
| 1 | 2025-09-04 12:00 | bearish engulfing | 4302.61 | downtrend | support (2.26%) | 1.89x | -0.67% | searah=Ya, di S/R=Tidak, konfirmasi=Ya | gagal |
| 2 | 2025-09-05 08:00 | hammer (bullish) | 4415.57 | uptrend | resistance (1.65%) | 1.07x | -3.06% | searah=Ya, di S/R=Tidak, konfirmasi=Tidak | gagal |
| 3 | 2025-09-06 04:00 | hammer/inverted-ish (bearish close) | 4310.35 | downtrend | support (1.34%) | 0.28x | -0.28% | searah=Ya, di S/R=Ya, konfirmasi=Ya | LOLOS |
| 4 | 2025-09-06 20:00 | bullish engulfing | 4271.69 | downtrend | support (1.21%) | 0.39x | +0.55% | searah=Tidak, di S/R=Ya, konfirmasi=Ya | gagal |
| 5 | 2025-09-07 08:00 | bullish engulfing | 4308.76 | downtrend | support (2.06%) | 0.43x | -0.27% | searah=Tidak, di S/R=Tidak, konfirmasi=Tidak | gagal |
| 6 | 2025-09-07 16:00 | hammer/inverted-ish (bearish close) | 4291.32 | downtrend | support (1.66%) | 0.51x | +0.29% | searah=Ya, di S/R=Tidak, konfirmasi=Tidak | gagal |
| 7 | 2025-09-07 20:00 | bullish engulfing | 4303.84 | downtrend | support (1.95%) | 0.6x | +0.14% | searah=Tidak, di S/R=Tidak, konfirmasi=Ya | gagal |
| 8 | 2025-09-08 04:00 | bearish engulfing | 4289.82 | downtrend | support (1.63%) | 0.57x | +0.48% | searah=Ya, di S/R=Tidak, konfirmasi=Tidak | gagal |
| 9 | 2025-09-08 08:00 | bullish engulfing | 4310.47 | uptrend | support (2.1%) | 1.25x | +1.38% | searah=Ya, di S/R=Tidak, konfirmasi=Ya | gagal |
| 10 | 2025-09-08 16:00 | bearish engulfing | 4291.27 | downtrend | support (1.66%) | 1.25x | +0.30% | searah=Ya, di S/R=Tidak, konfirmasi=Tidak | gagal |

**Hasil ronde:** 1/10 pola LOLOS checklist 3 syarat; konfirmasi arah benar 5/10.
**Kesimpulan:** mayoritas pola gagal minimal 1 syarat — persis seperti teori: pola tanpa konteks tidak ada artinya.
Tanpa posisi uang asli (paper only).

## Kuis Ronde 2
**Q:** Dari 10 pola ETH di atas, berapa yang LOLOS checklist 3 syarat, dan berapa yang konfirmasinya benar?
**A:** LOLOS 1/10; konfirmasi benar 5/10.
**Verifikasi:** dihitung dari tabel di atas (kolom Verdict & Close berikut). Pola tanpa konteks mayoritas gagal.
**Status: PASS ✅**