# Pelajaran 46 — Aturan Keras: Jangan Trade Setup LTF Melawan Bias HTF (Hari-4, 23 Nov 2026)

**Track:** Multi-Timeframe & Sistem Trading | **Level:** Lanjut | **XP:** 50

**Ringkasan materi:** Jika bias harian dan 4H bullish, setup short di 15 menit harus dilewati; timeframe rendah hanya dipakai untuk mencari entry searah bias timeframe tinggi.

**Kuis Ronde 1:** Jika daily bullish tetapi 15 menit memunculkan setup short, tindakan yang sesuai aturan ini adalah...
   - [0] Lewati setup short dan tunggu setup long searah bias HTF
   - [1] Langsung short dengan ukuran besar karena sinyal 15 menit lebih cepat
   - [2] Abaikan daily karena timeframe kecil selalu lebih akurat
   - [3] Beli dan jual sekaligus tanpa rencana
**Jawaban benar: [0] Lewati setup short dan tunggu setup long searah bias HTF** (quizCorrect=true)

**Status: Mahir (3 ronde, terverifikasi dari data klines Binance s.d. 19 Nov 2026 — jendela crash 20–21 Nov DIKECUALIKAN).**

## Ronde 1 — Bias HTF vs Setup LTF (19 Nov 2026)

| Aset | D1: close vs EMA50 / EMA200 | Struktur | Bias D1 | Bias H4 |
|---|---|---|---|---|
| BTC | 61.986,73 vs 75.179,39 / 75.296,49 | LH + LL | **BEARISH** | BEARISH |
| ETH | 1.757,32 vs 2.207,07 / 2.235,36 | LH (HH ya, HL tidak) | **BEARISH** | BEARISH |
| SOL | 73,15 vs 92,27 / 91,63 | LH + LL | **BEARISH** | BEARISH |

**Semua aset BEARISH di D1 dan H4 pada 19 Nov 2026.** Setup engulfing M15 di 19 Nov:

| Aset | Setup M15 | Keputusan |
|---|---|---|
| BTC 14:45 | bearish engulfing | AMBIL (searah) |
| BTC 21:00 | bearish engulfing | AMBIL (searah) |
| BTC 23:30 | bullish engulfing | **LEWATI** |
| ETH 16:45 | bearish engulfing | AMBIL (searah) |
| ETH 19:15 / 20:30 / 23:30 | bullish engulfing ×3 | **LEWATI** |
| SOL 16:00 / 18:15 | bullish engulfing ×2 | **LEWATI** |
| SOL 16:45 / 23:00 | bearish engulfing ×2 | AMBIL (searah) |

**11 setup M15, 6 harus dilewati (54,5%) — semuanya long melawan bias bearish.**
Tanpa aturan ini, lebih dari separuh "peluang" intraday hari itu adalah jebakan arah.

## Ronde 2 — Review (SOL H4 vs M5)

Bias SOL H4 **BEARISH**, D1 **BEARISH**. Dari 7 setup engulfing M5 terakhir, **6 harus
dilewati** (semua long). Hanya short yang searah yang boleh dipertimbangkan.

**Kuis segar R2:** Bias SOL H4 BEARISH; dari 7 setup engulfing M5, berapa yang harus dilewati? → 6 dilewati dari 7

## Ronde 3 — Review (bias 1h vs M5)

Bias 1h: BTC **BEARISH**, ETH **BEARISH**, SOL **BEARISH** — sejalan dengan D1.
Setup M5 BTC: 5 setup, **2 dilewati** (long melawan bias 1h).

Catatan penting: bias 1h dan D1 kali ini sama, tapi itu tidak selalu terjadi. Aturan
yang dipakai: **D1/4h menentukan bias, 1h ke bawah hanya timing**. Bila 1h bullish
sementara D1 bearish, setup long 1h tetap dilewati — 1h bukan HTF.

**Kuis segar R3:** Bias BTC 1h vs D1 bisa berbeda — mana yang dipakai untuk filter setup M5? → 1h BEARISH (D1 BEARISH dari R1); M5 dilewati 2/5

**Total 3 ronde: aturan keras ini memangkas 6/11 + 6/7 + 2/5 setup LTF.**
Bias HTF bukan ramalan — ia diperbarui tiap pagi dan tiap close 4H, dan bila D1
menembus higher low terakhir, bias harus diubah, bukan dipertahankan karena ego.
---
*Paper trading saja — tidak ada live real-money, tidak ada API key.*
