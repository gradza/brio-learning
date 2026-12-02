# Pelajaran 48 — Bank Skill agiprolabs/claude-trading-skills: 68 Skill Trading Siap Pakai (Hari-4, 23 Nov 2026)

**Track:** AI, Grok, On-chain & Keamanan | **Level:** Lanjut | **XP:** 50

**Ringkasan materi:** Bank skill agiprolabs/claude-trading-skills berisi 68 skill modular untuk asisten AI, tetapi skill itu adalah prosedur dan checklist, bukan jaminan profit.

**Kuis Ronde 1:** Apa fungsi utama bank skill trading tersebut?
   - [0] Menyediakan prosedur dan checklist modular agar analisis AI lebih konsisten dan bisa diverifikasi
   - [1] Menjamin profit 68 strategi tanpa perlu verifikasi
   - [2] Memberikan sinyal beli dan jual yang pasti benar
   - [3] Menggantikan manajemen risiko dan audit manusia
**Jawaban benar: [0] Menyediakan prosedur dan checklist modular agar analisis AI lebih konsisten dan bisa diverifikasi** (quizCorrect=true)

**Status: Mahir (3 ronde, terverifikasi dari data klines Binance s.d. 19 Nov 2026 — jendela crash 20–21 Nov DIKECUALIKAN).**

## Ronde 1 — Verifikasi Bank Skill (bukan sekadar percaya angka 68)

**Fakta terverifikasi dari filesystem (23 Nov 2026):**
- Terinstal: **61 skill** di `~/workspace/custom-skills/claude-trading-skills/reference/skills/`
- Upstream: 68 skill. **7 skill eksekusi DIKECUALIKAN** dan tercatat di
  `reference/excluded-execution-skills.md` (dex-execution, solana-tx-building,
  jito-bundles, rl-execution, copy-trading, raptor-dex, prediction-market-live-ops)
  — semuanya menyentuh uang sungguhan / private key. Status: DITUNDA, bukan dihapus.

**Koreksi nama (temuan penting):** nama-nama contoh di materi TIDAK ADA verbatim
di bank skill:
- `market-regime` → padanan: **`regime-detection`** ✓ ada
- `fibonacci-analysis` → **tidak ada skill khusus** (pakai `ohlcv-processing` / `custom-indicators`)
- `backtest-review` → padanan: **`walk-forward-validation`** ✓ ada
- `risk-management` ✓ ada, `trade-journal` ✓ ada

**Alur 5 skill untuk satu analisis BTC 4h:**
1. `regime-detection` — tentukan rezim (BTC 4h: BEARISH, close 61.986,73 < EMA50 66.403,10)
2. `risk-management` — risiko 1% dari modal
3. `position-sizing` — qty dari risiko / jarak stop (lihat L44)
4. `walk-forward-validation` — gate: strategi harus lolos OOS (lihat L55: EMA 20/50 TIDAK lolos → NO-GO)
5. `trade-journal` — catat setup, alasan, dan hasil untuk evaluasi

Skill terkait lain yang terverifikasi ada: `correlation-analysis`, `volatility-modeling`,
`kelly-criterion`, `volatility-modeling`, `strategy-framework`, `feature-engineering`.

## Ronde 2 — Review (alur skill di SOL 4h)

Skill terverifikasi ada: regime-detection, risk-management, position-sizing,
walk-forward-validation, trade-journal, volatility-modeling.
Regime SOL 4h: **BEARISH**. ATR(14) SOL 4h: **1,59**. Contoh risk: entry 73,15,
stop 1,5× ATR = 70,76, qty 1% ($100) = **41,82 SOL**.
Gate WFA: lihat L55 R2 — EMA 20/50 SOL OOS 2024 -15,04%, 2025 -13,52%, 2026 -6,5%
→ **NO-GO**. Skill `walk-forward-validation` menjalankan fungsinya: menolak strategi,
bukan mengesahkannya.

**Kuis segar R2:** Skill mana yang dipakai untuk memverifikasi strategi sebelum live, dan apa putusannya untuk SOL? → walk-forward-validation; putusan mengikuti hasil L55 R2

## Ronde 3 — Review (alur skill di ETH 1h)

Skill terverifikasi ada (termasuk `correlation-analysis`). Regime ETH 1h: **BEARISH**.
ATR(14) ETH 1h: **22,01**. Contoh risk: entry 1.757,32, stop 1,5× ATR = 1.724,30,
qty 1% = **3,0283 ETH**. Gate WFA: lihat L55 R3 — EMA 20/50 ETH OOS tidak stabil
(2024 -7,96%, 2025 +53,99% dari 1 trade, 2026 +2,63%) → **NO-GO**.

**Kuis segar R3:** Kenapa hanya 3-5 skill yang diaktifkan, bukan ke-61 sekaligus? → 61 skill sekaligus = noise + konflik; 3-5 relevan per tugas, masing-masing terverifikasi manual

**Total 3 ronde: 68 skill ≠ 68 edge. Skill adalah prosedur + checklist agar analisis
konsisten dan bisa diverifikasi — hasil AI tetap wajib diaudit manual, dan tidak
ada API key / seed phrase yang boleh diberikan ke skill apa pun.**
---
*Paper trading saja — tidak ada live real-money, tidak ada API key.*
