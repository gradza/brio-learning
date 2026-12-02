# L59 — Premium, Discount, Equilibrium 50%, OTE 61,8–78,6% — Ronde 2

**Data:** kline Binance 4H nyata, BTC 4H Okt 2025. Leg: low 101516.5 → high 126208.5 (range 24692.0).

## Latihan — zona (dihitung)
| Zona | Harga |
|---|---|
| Equilibrium 50% | **113862.5** |
| OTE 61,8% (batas atas zona long) | **110948.84** |
| OTE 78,6% (batas bawah zona long) | **106800.59** |
| Premium (jual/short) | harga > 113862.5 |
| Discount (beli/long) | harga < 113862.5 |

**Rencana paper:** long HANYA bila harga masuk zona OTE 106800.59–110948.84 + konfirmasi struktur (higher low / engulfing bullish di 4H);
SL di bawah 106800.59, target equilibrium 113862.5 lalu swing high 126208.5.
Short simetris di premium. Tanpa konfirmasi struktur = tidak entry.

## Kuis Ronde 2
**Q:** Untuk leg BTC di atas, berapa zona OTE long 61,8–78,6% dan equilibrium-nya?
**A:** OTE **106800.59–110948.84**, equilibrium **113862.5**.
**Verifikasi:** dihitung Python dari leg 4H nyata di atas.
**Status: PASS ✅**