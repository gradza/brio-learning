# Metode Trading Harian mkbijaksana + Rencana Bot/Cron Rekomendasi

Per 23 Nov 2026 21:03 WIB. Sumber: post @mkbijaksana status 2124782600489230734
(diposting ~15:00 WIB 23 Nov 2026). x.com diblokir (403), Wayback tidak punya
snapshot — teks lengkap diambil dari mirror TwStalker. Promosi bootcamp diabaikan
sesuai permintaan Melatix. Post ini ada 3 bagian (PART I, II, III) + 6 gambar.

## 1. Metodenya (ringkas, sesuai post)

Premis: kondisi pasar saat ini lebih enak trading harian dengan jumlah kecil.

**PART I — Screening (pilih token):**
- Exchange bebas; lihat market **futures** walau mau trading spot — gunanya melihat
  mana yang "dilirik" pasar dengan volume cukup besar untuk ditrading harian.
- Long: sortir **TOP GAINERS**. Short: sortir **TOP LOSERS**.
- Masukkan ke watchlist, lalu filter: **volume 24 jam di atas 5 juta USD**.

**PART II — Entry:**
- Timeframe **15M** (boleh 5M atau 1H, syarat tetap sama). Satu-satunya indikator: **EMA 21**.
- Tunggu candle 15M **close di atas EMA 21** (buy) atau **di bawah EMA 21** (short).
- Syarat candle entry (buy; short = cerminan):
  1. Candle hijau **solid**, wick atas sedikit atau tidak ada.
  2. **Volume relatif besar** dibanding candle sebelumnya.
  3. (Opsional) candle hijau "makan" candle merah sebelumnya.
- Hindari (dari gambar 3): candle yang **terlalu besar atau terlalu atas**
  (habis naik lama lalu ada candle hijau besar).
- Kalau syarat tidak terpenuhi, tunggu saja — jangan dipaksakan.
- Entry pakai **limit order** — kalau harga tidak sampai ke limit, tidak ke-trigger.

**PART III — TP & SL:**
- TP: tidak ada target tetap; **close saat profit sudah 2–3x risiko**.
- SL: **di bawah candle hijau entry, atau di EMA 21 — mana yang lebih dekat**.
- Sizing: jangan sampai loss semua kapital dalam 1 trade; jangan rakus. Bahkan
  untuk degen: jangan sampai habis dalam 5 trade; minimal bertahan 10–20 trade.

Contoh di gambar: ELSAUSDT (+33,02%, vol 18,95M) untuk long; ACEUSDT (−25,21%,
vol 26,37M) untuk short. Keduanya 15M, EMA 21, TradingView, 23 Nov 2026.

## 2. Catatan jujur sebelum membangun

- Ini metode **momentum-chasing**: beli top gainer setelah candle kuat di atas EMA 21.
- Temuan kurikulum Trading Kripto Day-4 (Brio, terverifikasi): strategi berbasis EMA
  **gagal** walk-forward analysis — EMA 20/50 gagal di BTC/SOL/ETH (9 jendela OOS,
  hanya 3 positif); EMA 9/21 BTC in-sample +78,66% → out-of-sample −0,98%.
  Jadi metode ini **belum terbukti** — backtest yang menentukan lanjut atau tidak.
- Post tidak memberi angka pasti untuk "volume relatif besar", "solid", dan
  "terlalu besar/terlalu atas" — rencana di bawah menetapkan ambang ukur yang
  eksplisit, lalu mengujinya di backtest (bukan menebak).

## 3. Rencana bot/cron "MK-Method" — rekomendasi saja, TANPA auto trading

### 3.1 Output bot (format tiap rekomendasi)

```
Token: ELSAUSDT (contoh format)
Arah: LONG
Entry (limit): <harga close candle sinyal>
SL: <harga>
TP1 (2R): <harga> | TP2 (3R): <harga>
Risiko per trade: <R dalam USD/%>
Alasan: close 15M di atas EMA 21; body 72% range; wick atas 8%; volume 1,8x candle sebelumnya; engulfing: ya/tidak
Waktu sinyal: <WIB> | TF: 15M | Volume 24j: <USD>
```

Tidak ada order, tidak ada API key trading, tidak ada koneksi ke exchange
untuk eksekusi. Hanya rekomendasi + laporan.

### 3.2 Sumber data (publik, tanpa login/key)

- Screening: Binance Futures `GET /fapi/v1/ticker/24hr` (USDT perpetuals) —
  sortir `priceChangePercent` (top gainers / top losers), filter
  `quoteVolume > 5.000.000`. Alternatif spot: `/api/v3/ticker/24hr`.
- Chart: Binance `GET /fapi/v1/klines?interval=15m&limit=100` → hitung EMA 21.
- Data crash 20–21 Nov 2026 **dikecualikan** dari backtest (aturan Melatix:
  crash itu anomali, bukan bukti representatif).

### 3.3 Aturan yang diterjemahkan ke kode (ambang eksplisit)

**LONG** (short = cerminan):
1. Close candle 15M terakhir > EMA 21.
2. Body candle ≥ 60% dari range candle (solid).
3. Upper wick ≤ 20% dari range candle.
4. Volume candle ≥ 1,5x volume candle sebelumnya (proxy "relatif besar";
   alternatif yang diuji di backtest: volume > rata-rata 20 candle).
5. Opsional (skor, bukan syarat wajib): candle engulfing candle merah sebelumnya.
6. Filter hindari: range candle > 2× ATR(14) 15M, ATAU harga sudah > 3% di atas
   EMA 21 setelah naik panjang (proxy "terlalu besar / terlalu atas").
7. Entry: limit order di **harga close candle sinyal**. Harga tidak kembali
   ke situ → tidak ada trade (sesuai post).
8. SL long = max(low candle entry, EMA 21 saat entry) — yang lebih dekat ke
   harga entry. SL short = min(high candle entry, EMA 21).
9. Risiko R = |entry − SL|. TP1 = entry ± 2R, TP2 = entry ± 3R.
   Default rekomendasi: TP di **2R** (ujung konservatif dari "2–3x risiko").
10. Sizing (untuk rekomendasi): risiko maks **1% modal per trade**.
    (Post hanya bilang jangan habis dalam 1 trade dan bertahan 10–20 trade;
    1% membuat 20 loss beruntun = −20% modal, masih bertahan.)

**Filter tambahan (opsional, dari kurikulum Day-4):** bias HTF — 1H/4H EMA 21
searah dengan sinyal. Day-4 menemukan filter bias HTF memotong banyak setup
buruk (6/11 + 6/7 + 2/5 setup LTF ditolak). Diuji di backtest sebagai varian
on/off, bukan asumsi.

### 3.4 Arsitektur

- Satu script Python `mk_method_scan.py` (stdlib + `requests`; tanpa API key):
  screen → watchlist → cek sinyal 15M → tulis rekomendasi ke JSON + Markdown
  harian di `~/workspace/brio-belajar/trading-kripto/mk-method/`.
- Cron:
  - **Fase 1 (validasi): tiap 1 jam** — memeriksa candle 15M terakhir yang
    sudah close. Murah (24 run/hari); sinyal bisa telat ≤ 1 jam, masih wajar
    untuk trading harian seperti premis post.
  - **Fase 2 (bila hasil bagus): tiap 15 menit** (menit :01, :16, :31, :46,
    tepat setelah candle close) — 96 run/hari.
- Laporan ke chat utama **hanya bila ada sinyal baru**. Dedup: jangan ulang
  sinyal token+arah yang sama dalam 4 jam kecuali kondisi berubah.
- Tidak ada cron yang mengeksekusi trade. Tidak ada penyimpanan API key.

### 3.5 Gerbang validasi (wajib sebelum rekomendasi dipakai serius)

1. **Backtest** aturan §3.3 pada klines 15M Binance 2024–2025 (BTC, ETH, SOL
   + 10 altcoin yang pernah masuk top-gainer): hitung win rate, rata-rata R,
   profit factor, max drawdown, jumlah trade. Bandingkan varian: volume 1,5x
   vs rata-rata-20; dengan/tanpa filter hindari; dengan/tanpa bias HTF.
2. **Forward test kertas 1–2 minggu**: catat semua sinyal + hasil hipotetis
   (TP 2R / SL kena / belum selesai), tanpa uang.
3. **Keputusan lanjut/tidak oleh Melatix** setelah backtest. Bila hasil jelek,
   laporkan jujur dan berhenti — metode tidak dipaksakan.
4. Hubungan dengan studi snaptrader besok (cron 24 Nov 17:00 WIB): studi itu
   merancang perekomendasi entry/exit secara umum; metode ini adalah kandidat
   **modul strategi pertama** untuk alat tersebut, bukan proyek terpisah yang
   tumpang tindih.

### 3.6 Tahapan kerja

1. Tulis `mk_method_scan.py` + definisi aturan (§3.3) — 1 hari kerja.
2. Backtest + laporan hasil (§3.5 langkah 1).
3. Bila layak: forward test kertas + cron Fase 1 (1 jam).
4. Bila forward test bagus: cron Fase 2 (15 menit) + evaluasi naik/turunkan.
5. Tidak ada auto trading di tahap apa pun tanpa persetujuan eksplisit Melatix.
