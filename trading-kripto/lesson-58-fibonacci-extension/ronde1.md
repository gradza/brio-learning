# L58 — Fibonacci Extension 127,2% / 161,8% / 261,8% — Ronde 1

**Data:** kline Binance daily nyata, BTC/USDT daily. Swing low 113899.0 (2025-10-01) → swing high 126208.0 (2025-10-06), pullback 119573.0.
Rumus: target = pullback + rasio × (high − low). Range leg = 12309.0.

## Latihan — target extension (dihitung, bukan dikira-kira)
| Level | Rumus | Target |
|---|---|---|
| 127,2% | 119573.0 + 1,272 × 12309.0 | **135230.05** |
| 161,8% | 119573.0 + 1,618 × 12309.0 | **139488.96** |
| 261,8% | 119573.0 + 2,618 × 12309.0 | **151797.96** |

**Rencana ambil profit bertahap (paper):** jual 1/3 di 127,2%, 1/3 di 161,8%, sisanya runner ke 261,8% dengan SL naik ke breakeven setelah 127,2% tercapai.
**Invalidasi:** close daily di bawah pullback 119573.0 = leg batal, semua target batal.
Pullback 9 Okt dipakai (sebelum crash 10 Okt ke 101516). Target 161,8% TIDAK tercapai di Okt 2025 (high maks pasca-pullback 115912 pada 13 Okt) — target extension bukan janji, butuh invalidasi.
**Hasil nyata:** target 161,8% TIDAK tercapai di Okt 2025 (high maks pasca-pullback 115.912 pada 13 Okt) — extension adalah peta, bukan janji.

## Kuis Ronde 1
**Q:** Swing low $60.000, swing high $70.000, pullback $65.000 → target extension 161,8%?
**A:** $65.000 + 1,618 × $10.000 = **$81.180**.
**Verifikasi:** `fib_extension(60000, 70000, 65000)` = {'127.2%': 77720.0, '161.8%': 81180.0, '261.8%': 91180.0} — cocok dengan jawaban Space.
**Status: PASS ✅**