# L58 — Fibonacci Extension 127,2% / 161,8% / 261,8% — Ronde 3

**Data:** kline Binance daily nyata, SOL/USDT daily. Swing low 144.67 (2025-07-01) → swing high 217.95 (2025-08-29), pullback 197.43.
Rumus: target = pullback + rasio × (high − low). Range leg = 73.28.

## Latihan — target extension (dihitung, bukan dikira-kira)
| Level | Rumus | Target |
|---|---|---|
| 127,2% | 197.43 + 1,272 × 73.28 | **290.64** |
| 161,8% | 197.43 + 1,618 × 73.28 | **316.0** |
| 261,8% | 197.43 + 2,618 × 73.28 | **389.28** |

**Rencana ambil profit bertahap (paper):** jual 1/3 di 127,2%, 1/3 di 161,8%, sisanya runner ke 261,8% dengan SL naik ke breakeven setelah 127,2% tercapai.
**Invalidasi:** close daily di bawah pullback 197.43 = leg batal, semua target batal.



## Kuis Ronde 3
**Q:** Untuk leg SOL di atas (low 144.67, high 217.95, pullback 197.43), berapa target extension 161,8%?
**A:** **316.0** (=197.43 + 1,618 × 73.28).
**Verifikasi:** dihitung Python dari candle daily nyata di atas.
**Status: PASS ✅**