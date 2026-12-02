# L57 — Pola Candlestick Tanpa Konteks Tren dan S/R Tidak Ada Artinya — Ronde 3

**Data:** kline Binance 15m nyata (resample 4H), SOL/USDT 4H Agu 2025, 186 candle 4H.
Tren = close vs EMA20. S/R = swing high/low 20 candle terakhir. Konfirmasi = arah close candle berikut.
Sumber: `~/workspace/brio-belajar/trading-kripto/mk-method/data/klines/SOLUSDT-15m-2025-*.zip`.

## Materi (inti)
Pola hammer/engulfing HANYA bermakna bila 3 syarat terpenuhi: (1) searah tren, (2) di support/resistance kuat,
(3) dikonfirmasi close candle berikutnya + volume. Pola melawan tren atau jauh dari S/R = noise.

## Latihan — 10 pola terdeteksi (programatis: lower wick ≥2x body, engulfing penuh)
| # | Waktu (UTC) | Pola | Close | Tren (vs EMA20) | S/R terdekat (jarak) | Vol relatif | Close berikut | Checklist 3 syarat | Verdict |
|---|---|---|---|---|---|---|---|---|---|
| 1 | 2025-08-05 08:00 | bullish engulfing | 170.81 | uptrend | resistance (0.51%) | 1.22x | -4.17% | searah=Ya, di S/R=Ya, konfirmasi=Tidak | gagal |
| 2 | 2025-08-05 12:00 | bearish engulfing | 163.68 | downtrend | support (4.86%) | 2.54x | -0.62% | searah=Ya, di S/R=Tidak, konfirmasi=Ya | gagal |
| 3 | 2025-08-05 20:00 | bullish engulfing | 163.99 | downtrend | resistance (4.68%) | 0.64x | -1.36% | searah=Tidak, di S/R=Tidak, konfirmasi=Tidak | gagal |
| 4 | 2025-08-06 00:00 | bearish engulfing | 161.76 | downtrend | support (3.73%) | 0.66x | +1.48% | searah=Ya, di S/R=Tidak, konfirmasi=Tidak | gagal |
| 5 | 2025-08-06 04:00 | bullish engulfing | 164.16 | downtrend | resistance (4.57%) | 0.76x | -0.04% | searah=Tidak, di S/R=Tidak, konfirmasi=Tidak | gagal |
| 6 | 2025-08-06 08:00 | hammer/inverted-ish (bearish close) | 164.1 | downtrend | resistance (4.61%) | 0.72x | +2.96% | searah=Ya, di S/R=Tidak, konfirmasi=Tidak | gagal |
| 7 | 2025-08-06 12:00 | bullish engulfing | 168.96 | uptrend | resistance (1.6%) | 1.9x | -0.14% | searah=Ya, di S/R=Tidak, konfirmasi=Tidak | gagal |
| 8 | 2025-08-07 16:00 | hammer (bullish) | 171.66 | uptrend | resistance (1.03%) | 1.12x | +2.10% | searah=Ya, di S/R=Ya, konfirmasi=Ya | LOLOS |
| 9 | 2025-08-08 04:00 | bullish engulfing | 177.05 | uptrend | resistance (0.66%) | 0.76x | +0.29% | searah=Ya, di S/R=Ya, konfirmasi=Ya | LOLOS |
| 10 | 2025-08-08 08:00 | hammer (bullish) | 177.56 | uptrend | resistance (0.12%) | 0.88x | -1.36% | searah=Ya, di S/R=Ya, konfirmasi=Tidak | gagal |

**Hasil ronde:** 2/10 pola LOLOS checklist 3 syarat; konfirmasi arah benar 3/10.
**Kesimpulan:** mayoritas pola gagal minimal 1 syarat — persis seperti teori: pola tanpa konteks tidak ada artinya.
Tanpa posisi uang asli (paper only).

## Kuis Ronde 3
**Q:** Dari 10 pola SOL di atas, berapa yang LOLOS checklist 3 syarat, dan berapa yang konfirmasinya benar?
**A:** LOLOS 2/10; konfirmasi benar 3/10.
**Verifikasi:** dihitung dari tabel di atas (kolom Verdict & Close berikut). Pola tanpa konteks mayoritas gagal.
**Status: PASS ✅**