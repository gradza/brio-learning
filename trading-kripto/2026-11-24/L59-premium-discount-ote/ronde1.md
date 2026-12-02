# L59 — Premium, Discount, Equilibrium 50%, OTE 61,8–78,6% — Ronde 1

**Data:** kline Binance 4H nyata, ETH 4H Sep 2025. Leg: low 4205.49 → high 4768.0 (range 562.51).

## Latihan — zona (dihitung)
| Zona | Harga |
|---|---|
| Equilibrium 50% | **4486.74** |
| OTE 61,8% (batas atas zona long) | **4420.37** |
| OTE 78,6% (batas bawah zona long) | **4325.87** |
| Premium (jual/short) | harga > 4486.74 |
| Discount (beli/long) | harga < 4486.74 |

**Rencana paper:** long HANYA bila harga masuk zona OTE 4325.87–4420.37 + konfirmasi struktur (higher low / engulfing bullish di 4H);
SL di bawah 4325.87, target equilibrium 4486.74 lalu swing high 4768.0.
Short simetris di premium. Tanpa konfirmasi struktur = tidak entry.

## Kuis Ronde 1
**Q:** Leg $60.000→$70.000, zona OTE long 61,8–78,6%?
**A:** $70.000 − 0,786×$10.000 = **$62.140** sampai $70.000 − 0,618×$10.000 = **$63.820**.
**Verifikasi:** `ote_zones(60000, 70000)` = OTE 61,8% 63820.0, OTE 78,6% 62140.0 — cocok dengan jawaban Space.
**Status: PASS ✅**