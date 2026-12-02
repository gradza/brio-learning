# Pelajaran 8 — Putaran 1: Checklist Analisis Top-Down BTC/USDT

Space: Trading Kripto · 2026-11-20 · Jalur: AI, Grok, On-chain & Keamanan
Kuis putaran 1: apa fungsi resmi Grok dari xAI? Jawaban benar indeks 1 —
chatbot dan asisten riset / AI agent untuk membantu analisis, BUKAN bot trading.

> CATATAN JUJUR: Grok TIDAK diakses langsung dari environment ini.
> Checklist di bawah disusun sendiri dari materi pelajaran (analisis
> top-down: bias HTF → zona MTF → timing LTF → SL → ukuran posisi → R:R),
> lalu tiap poinnya diverifikasi terhadap data chart NYATA BTC/USDT dari
> Binance public REST API (klines D1/H1/M15, diambil 2026-11-20 19:44 WIB).
> Hasil verifikasi ada di r1_verifikasi.txt. Tidak ada klaim bahwa Grok
> yang menyusun atau memverifikasi checklist ini.

## Checklist top-down (sebelum entry, semua harus terjawab)

### A. Bias HTF — Daily (D1)
- [ ] A1. Apa arah tren D1? (HH/HL naik = bullish, LH/LL turun = bearish)
- [ ] A2. Berapa % harga bergerak dalam 30 hari terakhir, dan apakah
      pergerakan itu searah atau sudah melemah?
- [ ] A3. Apakah harga sedang di dekat high/low 30 hari — alias di ujung
      pergerakan, bukan di tengah?

### B. Zona MTF — Hourly (H1)
- [ ] B1. Di mana zona support terdekat (low-low sebelumnya)?
- [ ] B2. Di mana zona resistance terdekat (high-high sebelumnya)?
- [ ] B3. Di mana posisi harga sekarang relatif terhadap kedua zona itu
      (di support / di resistance / di tengah-tengah)?

### C. Timing LTF — 15 menit (M15)
- [ ] C1. Apakah ada struktur pembalikan di M15 (HH/HL untuk long,
      LH/LL untuk short) atau harga masih bergerak searah tren HTF?
- [ ] C2. Apakah ada candle konfirmasi (close yang jelas menembus /
      memantul dari zona), bukan sekadar sumbu (wick)?

### D. Stop-loss (SL)
- [ ] D1. Di mana SL diletakkan — di luar zona (di bawah support untuk
      long, di atas resistance untuk short), bukan di dalam noise?
- [ ] D2. Apakah jarak entry → SL masuk akal dibanding ATR (tidak jauh
      lebih kecil dari ATR, supaya tidak kena goyangan acak)?

### E. Ukuran posisi (1% rule)
- [ ] E1. Berapa modal paper yang dipakai, dan berapa 1%-nya (risiko
      maksimum per trade)?
- [ ] E2. Berapa ukuran posisi dari rumus: risiko $ ÷ jarak entry–SL?

### F. Risk : Reward (R:R)
- [ ] F1. Berapa target (TP) dan apakah jarak entry → TP ≥ 2× jarak
      entry → SL (R:R minimal 1:2)?
- [ ] F2. Apakah TP berada di zona yang masuk akal (resistance/support
      berikutnya), bukan angka yang dikarang?

### G. Keputusan akhir
- [ ] G1. Apakah semua jawaban di atas searah (tidak ada yang
      bertentangan, mis. long melawan bias HTF)?
- [ ] G2. Kalau ada satu saja poin yang belum terjawab / tidak memenuhi
      syarat → TIDAK ENTRY. Menunggu adalah posisi yang sah.
