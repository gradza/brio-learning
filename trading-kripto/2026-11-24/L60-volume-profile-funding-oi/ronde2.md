# L60 — Volume Profile, POC, VAH/VAL + Funding Rate & Open Interest — Ronde 2

**Data chart:** kline Binance 4H nyata, ETH 4H Agu-Sep 2025. Volume Profile = volume-by-price 20 bin, value area 70%.

## Latihan 1 — Volume Profile (dihitung)
| Level | Harga |
|---|---|
| POC (volume terbanyak, 14.0% dari total volume) | **4356.11** |
| VAH (batas atas value area) | **4717.05** |
| VAL (batas bawah value area) | **4075.38** |
| Range | 3353.51 – 4957.67 |

## Latihan 2 — Breakout berhasil vs false breakout (close di atas VAH)
- BERHASIL: 2025-08-13 16:00 UTC, close 4738.72 vs VAH 4717.05, vol relatif 1.16x, candle berikut +0.20% → BREAKOUT BERHASIL.
- FALSE: 2025-08-22 16:00 UTC, close 4832.06 vs VAH 4717.05, vol relatif 2.36x, candle berikut -0.03% → FALSE BREAKOUT.
Total event close-di-atas-VAH dalam window: 5. Aturan: close kuat + volume ≥2x rata-rata + bertahan di atas VAH = sehat; close di atas VAH lalu candle berikut kembali ke bawah = false.

## Latihan 3 — Funding rate & Open Interest (OKX publik, tanpa key)
- Funding ETH pra-crash (s.d. 19 Nov 2026, n=87): rata-rata **2.2e-05/8 jam** (min -0.000109, maks 0.0001, ~2.37%/tahun) — **tidak ekstrem** (ambang ekstrem ≈0,1%/8 jam).
- Funding 22–24 Nov: rata-rata -2.7e-05/8 jam.
- Data funding 20–21 Nov (n=6) DIKECUALIKAN dari analisis (anomali crash, perintah Melatix 21 Nov).
- OI OKX 24 Nov ~10:20 WIB: BTC **$1.778.667.410**, ETH **$1.132.414.493**, SOL **$201.901.008** (endpoint `/api/v5/public/open-interest`, OKX saja, bukan seluruh pasar).
- Coinglass: homepage publik bisa dibaca (24 Nov), tapi tabel datanya JS-rendered — tidak ada angka yang diekstrak dari sana; semua angka funding/OI di atas dari OKX publik.
**Penilaian breakout:** breakout sehat = close di atas VAH + volume ≥2x + OI naik searah harga + funding tidak ekstrem. Funding pra-crash di atas memenuhi syarat "tidak ekstrem".

## Kuis Ronde 2
**Q:** Funding ETH pra-crash rata-rata 2.2e-05 per 8 jam — apakah ini funding ekstrem yang membatalkan breakout sehat?
**A:** TIDAK ekstrem — 2.2e-05 jauh di bawah ambang ~0,1%/8 jam; breakout dengan volume + OI searah tetap didukung.
**Verifikasi:** statistik funding OKX publik di atas (n=87).
**Status: PASS ✅**