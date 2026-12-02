# L58 — Fibonacci Extension 127,2% / 161,8% / 261,8% — Ronde 2

**Data:** kline Binance daily nyata, ETH/USDT daily. Swing low 3353.51 (2025-08-03) → swing high 4957.67 (2025-08-24), pullback 4205.49.
Rumus: target = pullback + rasio × (high − low). Range leg = 1604.16.

## Latihan — target extension (dihitung, bukan dikira-kira)
| Level | Rumus | Target |
|---|---|---|
| 127,2% | 4205.49 + 1,272 × 1604.16 | **6245.98** |
| 161,8% | 4205.49 + 1,618 × 1604.16 | **6801.02** |
| 261,8% | 4205.49 + 2,618 × 1604.16 | **8405.18** |

**Rencana ambil profit bertahap (paper):** jual 1/3 di 127,2%, 1/3 di 161,8%, sisanya runner ke 261,8% dengan SL naik ke breakeven setelah 127,2% tercapai.
**Invalidasi:** close daily di bawah pullback 4205.49 = leg batal, semua target batal.



## Kuis Ronde 2
**Q:** Untuk leg ETH di atas (low 3353.51, high 4957.67, pullback 4205.49), berapa target extension 161,8%?
**A:** **6801.02** (=4205.49 + 1,618 × 1604.16).
**Verifikasi:** dihitung Python dari candle daily nyata di atas.
**Status: PASS ✅**