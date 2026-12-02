# L57 — Pola Candlestick Tanpa Konteks Tren dan S/R Tidak Ada Artinya — Ronde 1

**Data:** kline Binance 15m nyata (resample 4H), BTC/USDT 4H Okt 2025, 186 candle 4H.
Tren = close vs EMA20. S/R = swing high/low 20 candle terakhir. Konfirmasi = arah close candle berikut.
Sumber: `~/workspace/brio-belajar/trading-kripto/mk-method/data/klines/BTCUSDT-15m-2025-*.zip`.

## Materi (inti)
Pola hammer/engulfing HANYA bermakna bila 3 syarat terpenuhi: (1) searah tren, (2) di support/resistance kuat,
(3) dikonfirmasi close candle berikutnya + volume. Pola melawan tren atau jauh dari S/R = noise.

## Latihan — 10 pola terdeteksi (programatis: lower wick ≥2x body, engulfing penuh)
| # | Waktu (UTC) | Pola | Close | Tren (vs EMA20) | S/R terdekat (jarak) | Vol relatif | Close berikut | Checklist 3 syarat | Verdict |
|---|---|---|---|---|---|---|---|---|---|
| 1 | 2025-10-05 08:00 | bearish engulfing | 123413.2 | uptrend | resistance (2.0%) | 1.76x | -0.53% | searah=Tidak, di S/R=Tidak, konfirmasi=Ya | gagal |
| 2 | 2025-10-06 20:00 | bearish engulfing | 124628.5 | uptrend | resistance (1.27%) | 0.68x | -0.28% | searah=Tidak, di S/R=Ya, konfirmasi=Ya | gagal |
| 3 | 2025-10-07 08:00 | bullish engulfing | 124397.2 | uptrend | resistance (1.46%) | 0.91x | -2.10% | searah=Ya, di S/R=Ya, konfirmasi=Tidak | gagal |
| 4 | 2025-10-07 16:00 | hammer/inverted-ish (bearish close) | 121593.6 | downtrend | support (0.4%) | 1.91x | -0.25% | searah=Ya, di S/R=Ya, konfirmasi=Ya | LOLOS |
| 5 | 2025-10-08 16:00 | bullish engulfing | 123381.8 | uptrend | resistance (2.29%) | 1.22x | -0.12% | searah=Ya, di S/R=Tidak, konfirmasi=Tidak | gagal |
| 6 | 2025-10-09 08:00 | bullish engulfing | 122672.9 | uptrend | support (1.76%) | 0.9x | -1.30% | searah=Ya, di S/R=Tidak, konfirmasi=Tidak | gagal |
| 7 | 2025-10-09 12:00 | bearish engulfing | 121079.4 | downtrend | support (0.47%) | 2.4x | -0.15% | searah=Ya, di S/R=Ya, konfirmasi=Ya | LOLOS |
| 8 | 2025-10-09 16:00 | hammer/inverted-ish (bearish close) | 120897.6 | downtrend | support (0.32%) | 1.53x | +0.56% | searah=Ya, di S/R=Ya, konfirmasi=Tidak | gagal |
| 9 | 2025-10-09 20:00 | bullish engulfing | 121579.3 | downtrend | support (1.65%) | 0.37x | -0.51% | searah=Tidak, di S/R=Tidak, konfirmasi=Tidak | gagal |
| 10 | 2025-10-10 08:00 | bullish engulfing | 121493.2 | downtrend | support (1.58%) | 0.4x | -2.08% | searah=Tidak, di S/R=Tidak, konfirmasi=Tidak | gagal |

**Hasil ronde:** 2/10 pola LOLOS checklist 3 syarat; konfirmasi arah benar 4/10.
**Kesimpulan:** mayoritas pola gagal minimal 1 syarat — persis seperti teori: pola tanpa konteks tidak ada artinya.
Tanpa posisi uang asli (paper only).

## Kuis Ronde 1
**Q:** Pernyataan paling benar tentang pola candlestick?
**A:** "Pola hanya valid bila searah tren, di support/resistance kuat, dan dikonfirmasi close candle berikutnya plus volume."
**Verifikasi:** jawaban Space; didukung data ronde ini — hanya 2/10 pola BTC yang memenuhi ketiganya.
**Status: PASS ✅**