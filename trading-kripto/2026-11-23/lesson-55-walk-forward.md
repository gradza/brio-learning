# Pelajaran 55 — Walk-Forward Analysis dan Pine Script v5: Tujuh Strategi Kanonik dan Hasil Uji Jujurnya (Hari-4, 23 Nov 2026)

**Track:** Bot, Backtesting & Eksekusi | **Level:** Lanjut | **XP:** 50

**Ringkasan materi:** Walk-forward analysis menguji strategi secara bergiliran di jendela out-of-sample, dan tujuh strategi kanonik Pine Script v5 menunjukkan bahwa tidak ada strategi sederhana yang lolos di semua pasar tanpa filter.

**Kuis Ronde 1:** Mengapa walk-forward analysis disebut standar emas validasi?
   - [0] Karena strategi diuji berulang kali di data out-of-sample yang belum dipakai untuk optimasi
   - [1] Karena strategi hanya diuji sekali di data yang sama dengan optimasi
   - [2] Karena WFA menjamin profit di masa depan
   - [3] Karena WFA menghapus semua biaya dan drawdown
**Jawaban benar: [0] Karena strategi diuji berulang kali di data out-of-sample yang belum dipakai untuk optimasi** (quizCorrect=true)

**Status: Mahir (3 ronde, terverifikasi dari data klines Binance s.d. 19 Nov 2026 — jendela crash 20–21 Nov DIKECUALIKAN).**

## Ronde 1 — Walk-Forward Analysis EMA 20/50 (BTC 1d, fee 0,1% + slippage 0,05%/sisi)

| Lipatan | IS (optimasi) | OOS (uji) | Donchian-20 OOS | RSI-14 MR OOS |
|---|---|---|---|---|
| IS 2023 → OOS 2024 | +39,88% (PF 4,56) | **+24,24%** (PF 2,07, 3 trade) | +43,23% | +12,16% |
| IS 2024 → OOS 2025 | +24,24% (PF 2,07) | **-1,35%** (PF 0,92, 3 trade) | -35,13% | +1,77% |
| IS 2025 → OOS 2026 | -1,35% (PF 0,92) | **-4,29%** (PF 0,53, 3 trade) | +3,78% | -25,08% |

**EMA 20/50 TIDAK lolos walk-forward:** OOS positif hanya di 1 dari 3 jendela,
dan makin memburuk (2024 → 2025 → 2026). Donchian-20 OOS: +43% lalu **-35%** —
strategi yang sama, rezim berbeda, hasil berlawanan. RSI mean-reversion OOS 2026:
**-25,08%**. Tidak ada satu pun dari 3 strategi kanonik yang stabil antar jendela.
Catatan: n trade per jendela hanya 3 — jauh dari ideal — tapi arahnya konsisten:
strategi sederhana tanpa filter tidak robust.

## Ronde 2 — Review (WFA EMA 20/50 SOL)

| Lipatan | IS | OOS | Donchian OOS | RSI-MR OOS |
|---|---|---|---|---|
| IS 2023 → OOS 2024 | **+304,92%** (PF 12,82) | **-15,04%** (PF 0,66, 4 trade) | +58,14% | +28,74% |
| IS 2024 → OOS 2025 | -15,04% | **-13,52%** (PF 0,49, 3 trade) | -7,31% | -32,29% |
| IS 2025 → OOS 2026 | -13,52% | **-6,50%** (PF 0,74, 5 trade) | -42,38% | -57,58% |

IS 2023 +304,92% adalah angka yang paling berbahaya di seluruh Hari-4: equity
curve in-sample yang spektakuler, lalu **tiga jendela OOS berturut-turut negatif**.
Inilah yang dimaksud materi: "profit factor di atas 1,5 di in-sample tetapi jatuh
di bawah 1,0 di out-of-sample".

**Kuis segar R2:** WFA EMA 20/50 SOL: apakah OOS stabil antar jendela (2024, 2025, 2026)? → {'IS 2023 -> OOS 2024': -15.04, 'IS 2024 -> OOS 2025': -13.52, 'IS 2025 -> OOS 2026': -6.5}

## Ronde 3 — Review (WFA EMA 20/50 ETH)

| Lipatan | IS | OOS | Donchian OOS | RSI-MR OOS |
|---|---|---|---|---|
| IS 2023 → OOS 2024 | +16,25% (PF 2,46) | **-7,96%** (PF 0,65, 4 trade) | +28,72% | +26,09% |
| IS 2024 → OOS 2025 | -7,96% | **+53,99%** (PF inf, **1 trade**) | +20,96% | -51,40% |
| IS 2025 → OOS 2026 | +53,99% | **+2,63%** (PF 1,14, 3 trade) | +2,04% | -30,91% |

⚠️ OOS 2025 +53,99% berasal dari **1 trade** — tidak bermakna statistik dan
tidak boleh dipakai sebagai bukti. RSI-MR OOS: +26% → -51% → -31%: runtuh total.

**Kuis segar R3:** WFA EMA 20/50 ETH: OOS 2024/2025/2026 — lolos walk-forward atau tidak? → {'IS 2023 -> OOS 2024': (-7.96, 0.65), 'IS 2024 -> OOS 2025': (53.99, 'inf (tanpa loss)'), 'IS 2025 -> OOS 2026': (2.63, 1.14)}

**Total 3 ronde: 9 jendela OOS EMA 20/50 (3 aset × 3 lipatan) — hanya 3 positif,
dan 2 di antaranya dari n ≤ 3 trade. Tujuh strategi kanonik = fondasi belajar,
bukan bot siap pakai. Hasil WFA buruk = terima sebagai informasi, jangan dipaksa
dengan menambah parameter (itu kembali ke overfitting).**
---
*Paper trading saja — tidak ada live real-money, tidak ada API key.*
