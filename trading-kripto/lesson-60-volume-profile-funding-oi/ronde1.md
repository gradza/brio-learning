# L60 — Volume Profile, POC, VAH/VAL + Funding Rate & Open Interest — Ronde 1

**Data chart:** kline Binance 4H nyata, BTC 4H Sep-Okt 2025. Volume Profile = volume-by-price 20 bin, value area 70%.

## Latihan 1 — Volume Profile (dihitung)
| Level | Harga |
|---|---|
| POC (volume terbanyak, 15.8% dari total volume) | **110776.0** |
| VAH (batas atas value area) | **116331.7** |
| VAL (batas bawah value area) | **107689.5** |
| Range | 101516.5 – 126208.5 |

## Latihan 2 — Breakout berhasil vs false breakout (close di atas VAH)
- BERHASIL: 2025-09-17 20:00 UTC, close 116402.5 vs VAH 116331.7, vol relatif 1.13x, candle berikut +0.97% → BREAKOUT BERHASIL.
- FALSE: 2025-09-12 16:00 UTC, close 116561.1 vs VAH 116331.7, vol relatif 1.26x, candle berikut -0.50% → FALSE BREAKOUT.
Total event close-di-atas-VAH dalam window: 5. Aturan: close kuat + volume ≥2x rata-rata + bertahan di atas VAH = sehat; close di atas VAH lalu candle berikut kembali ke bawah = false.

## Latihan 3 — Funding rate & Open Interest (OKX publik, tanpa key)
- Funding BTC pra-crash (s.d. 19 Nov 2026, n=87): rata-rata **6e-05/8 jam** (min -6.4e-05, maks 0.0001, ~6.54%/tahun) — **tidak ekstrem** (ambang ekstrem ≈0,1%/8 jam).
- Funding 22–24 Nov: rata-rata 1.7e-05/8 jam.
- Data funding 20–21 Nov (n=6) DIKECUALIKAN dari analisis (anomali crash, perintah Melatix 21 Nov).
- OI OKX 24 Nov ~10:20 WIB: BTC **$1.778.667.410**, ETH **$1.132.414.493**, SOL **$201.901.008** (endpoint `/api/v5/public/open-interest`, OKX saja, bukan seluruh pasar).
- Coinglass: homepage publik bisa dibaca (24 Nov), tapi tabel datanya JS-rendered — tidak ada angka yang diekstrak dari sana; semua angka funding/OI di atas dari OKX publik.
**Penilaian breakout:** breakout sehat = close di atas VAH + volume ≥2x + OI naik searah harga + funding tidak ekstrem. Funding pra-crash di atas memenuhi syarat "tidak ekstrem".

## Kuis Ronde 1
**Q:** Kombinasi paling mendukung breakout sehat?
**A:** "Close kuat di atas VAH dengan volume 2x rata-rata, open interest naik searah harga, dan funding tidak ekstrem."
**Verifikasi:** jawaban Space; konsisten dengan data ronde ini (funding BTC pra-crash rata-rata 0,006%/8 jam, jauh di bawah ambang ekstrem).
**Status: PASS ✅**