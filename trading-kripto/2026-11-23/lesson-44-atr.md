# Pelajaran 44 — ATR(14): Mengukur Volatilitas dan Jarak Stop 1,5–2× ATR (Hari-4, 23 Nov 2026)

**Track:** Indikator & Volume | **Level:** Lanjut | **XP:** 50

**Ringkasan materi:** ATR(14) mengukur rata-rata pergerakan harga selama 14 periode, dan stop loss yang adaptif sebaiknya berjarak 1,5 sampai 2 kali ATR agar tidak mudah tersapu noise.

**Kuis Ronde 1:** Jika ATR(14) 4H adalah 1.200 dolar, berapa jarak stop yang sesuai aturan 1,5–2× ATR?
   - [0] 1.800–2.400 dolar
   - [1] 300–500 dolar
   - [2] 100 dolar tanpa memperhatikan ATR
   - [3] 5.000 dolar agar tidak pernah tersentuh
**Jawaban benar: [0] 1.800–2.400 dolar** (quizCorrect=true)

**Status: Mahir (3 ronde, terverifikasi dari data klines Binance s.d. 19 Nov 2026 — jendela crash 20–21 Nov DIKECUALIKAN).**

## Ronde 1 — ATR(14) per 19 Nov 2026 (modal simulasi $10.000, risiko 1% = $100)

| Aset / TF | ATR(14) | Stop 1,5× ATR | Stop 2× ATR | Qty @1,5× ATR | Qty @2× ATR |
|---|---|---|---|---|---|
| BTC 4h | 1.027,76 | 1.541,64 | 2.055,52 | 0,0649 BTC | 0,0486 BTC |
| BTC 1h | 645,09 | 967,64 | 1.290,18 | 0,1033 BTC | 0,0775 BTC |
| ETH 4h | 34,80 | 52,19 | 69,60 | 1,9159 ETH | 1,4368 ETH |
| ETH 1h | 22,01 | 33,02 | 44,02 | 3,0283 ETH | 2,2712 ETH |

Contoh hitung (BTC 4h): entry ~61.986,73, stop 1,5× ATR = 1.541,64 di bawah entry,
qty = 100 / 1.541,64 = **0,0649 BTC**. Bandingkan contoh materi (ATR 1.200 → qty 0,055):
ATR aktual 19 Nov lebih kecil (1.027,76) karena volatilitas sudah mendingin setelah
penurunan Oktober — angka materi adalah ilustrasi, bukan angka pasar hari itu.

Pelajaran kunci: stop tetap $500 untuk semua kondisi itu salah — $500 sangat ketat saat
ATR 2.000 dan sangat longgar saat ATR 300. Ukuran posisi otomatis mengecil saat
volatilitas naik.

## Ronde 2 — Review (SOL)

| TF | ATR(14) | Stop 1,5× | Qty @1% ($100) |
|---|---|---|---|
| SOL 4h | 1,59 | 2,39 | 41,82 SOL |
| SOL 1h | 0,96 | 1,44 | 69,34 SOL |
| SOL 15m | 0,41 | 0,62 | 160,64 SOL |

Contoh: entry SOL 73,15 (4h), stop 70,76, qty 41,82 SOL. Di 15m, ATR hanya 0,41 —
stop 0,62 memberi qty 160,64 SOL untuk risiko yang sama $100. Risiko sama, ukuran
beda 4× lipat antar TF. Itulah fungsi ATR.

**Kuis segar R2:** ATR(14) SOL 4h terakhir dan stop 1,5x-nya? → ATR 1.59, stop 1,5x 2.39

## Ronde 3 — Review (BTC & ETH 15m vs 1h)

| Aset / TF | ATR(14) | Stop 1,5× | Qty @1% |
|---|---|---|---|
| BTC 15m | 302,76 | 454,15 | 0,2202 BTC |
| ETH 15m | 9,95 | 14,92 | 6,7011 ETH |
| BTC 1h | 645,09 | 967,64 | 0,1033 BTC |
| ETH 1h | 22,01 | 33,02 | 3,0283 ETH |

ATR 15m ≈ setengah ATR 1h — konsisten dengan skala waktu. Stop 15m yang dipakai di
TF 4h akan tersapu noise; stop 4h yang dipakai di 15m memboroskan risiko.

**Kuis segar R3:** Mengapa stop 1,5x ATR di 15m jauh lebih kecil (dalam $) daripada di 4h? → BTC 15m ATR 302.76 vs 1h 645.09 — ATR mengikuti TF

**Total 3 ronde: ATR lagging dan tidak memprediksi arah — tapi sebagai alat ukur jarak
dan ukuran posisi, ia konsisten di semua aset dan TF.**
---
*Paper trading saja — tidak ada live real-money, tidak ada API key.*
