# Pelajaran 8 — Putaran 2: Checklist Analisis Top-Down ETH/USDT

Space: Trading Kripto · 2026-11-20 · Jalur: AI, Grok, On-chain & Keamanan

Variasi dari putaran 1 (BTC/USDT): pair berbeda — ETH/USDT. Checklist yang
sama (bias HTF → zona MTF → timing LTF → SL → ukuran posisi → R:R), tapi
angka dan jawabannya diisi dari data ETH yang sebenarnya, bukan disalin
dari BTC.

> CATATAN JUJUR: Grok TIDAK diakses langsung dari environment ini.
> Checklist disusun dari materi pelajaran dan diverifikasi terhadap data
> chart NYATA ETH/USDT dari Binance public REST API (klines D1/H1/M15,
> diambil 2026-11-20 19:44 WIB). Hasil verifikasi ada di
> review2_verifikasi_eth.txt.

## Checklist top-down ETH/USDT (sebelum entry)

### A. Bias HTF — Daily (D1)
- [ ] A1. Arah tren D1? (HH/HL naik = bullish, LH/LL turun = bearish)
- [ ] A2. Berapa % pergerakan 30 hari terakhir, dan apakah searah?
- [ ] A3. Apakah ETH lebih lemah atau lebih kuat dari BTC dalam 30 hari
      yang sama (perbandingan antar-pair)?

### B. Zona MTF — Hourly (H1)
- [ ] B1. Zona support terdekat (low-low sebelumnya)?
- [ ] B2. Zona resistance terdekat (high-high sebelumnya)?
- [ ] B3. Posisi harga sekarang relatif terhadap kedua zona itu?

### C. Timing LTF — 15 menit (M15)
- [ ] C1. Ada struktur pembalikan di M15 atau harga masih searah tren HTF?
- [ ] C2. Ada candle konfirmasi (close jelas), bukan sekadar wick?

### D. Stop-loss (SL)
- [ ] D1. SL di luar zona, bukan di dalam noise?
- [ ] D2. Jarak entry → SL masuk akal dibanding ATR H1 dan ATR D1?

### E. Ukuran posisi (1% rule)
- [ ] E1. Modal paper dan 1%-nya (risiko maksimum per trade)?
- [ ] E2. Ukuran posisi = risiko $ ÷ jarak entry–SL?

### F. Risk : Reward (R:R)
- [ ] F1. Target (TP) dan apakah entry → TP ≥ 2× entry → SL?
- [ ] F2. Apakah TP berada di zona yang masuk akal, bukan angka karangan?

### G. Keputusan akhir
- [ ] G1. Apakah semua jawaban searah?
- [ ] G2. Kalau ada satu poin belum terjawab / tidak memenuhi syarat →
      TIDAK ENTRY.
