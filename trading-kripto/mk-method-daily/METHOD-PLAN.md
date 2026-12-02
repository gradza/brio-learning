# Metode Trading Harian mkbijaksana #2 — "Tips Trading buat Karyawan" (Daily Bullish Engulfing, Spot)

Per 23 Nov 2026 21:59 WIB. Sumber: post @mkbijaksana status 2118663473454289118
("Tips trading buat karyawan #1"). x.com diblokir (403), Wayback tidak dicek —
teks lengkap diambil dari mirror TwStalker (https://twstalker.com/mkbijaksana/status/2118663473454289118),
diakses 23 Nov 2026 ~22:00 WIB. Post ini TIDAK mengandung promosi bootcamp —
tidak ada yang perlu diabaikan. Hanya klaim dari post beliau sendiri yang
dikutip di bawah (bukan balasan orang lain di thread).

## 0. Teks post (verbatim, Bahasa Indonesia asli)

> Tips trading buat karyawan #1
>
> Spot aja
>
> Buka chart tiap pagi (daily close crypto jam 7 pagi WIB) - bisa buka sebelum
> berangkat kerja, atau di kantor sebelum kerja
>
> Maksimal 30-45 menit aja
>
> Cari crypto yang membentuk candle bullish engulfing
>
> Kalau gak ada setelah screening 15-20, gak usah trading
>
> Kalau ada, masuk aja buy
>
> Stop loss di bawah low candle-nya. Kalau di platform spot, bisa pakai OCO order
>
> Maksimal hold 2 posisi dalam 1 waktu
>
> Tutup chart, tinggal kerja dan hidup sehari-hari
>
> Besoknya lihat lagi
>
> Kalau yang kemarin udah cuan senilai 2x resiko, close
>
> Atau kalau maruk, ya hold aja terus
>
> Kalau kena stop loss, ya ngumpat dikit boleh lah
>
> Kalau masih hold 2 posisi, gak usah entry lagi
>
> Kalau sudah di-close posisi yang kemarin, boleh entry lagi
>
> Gitu aja terus
>
> Cuma 30-45 menit tiap hari
>
> Gak perlu mantengin chart apalagi pake banyak layar kayak influencer ngawur
>
> Not financial advice ya. Riset dan belajar sendiri dulu

## 1. Metodenya (ringkas, sesuai post)

- **Spot saja, LONG only** — tidak ada short (spot tidak bisa short), tidak ada leverage.
- **Timeframe DAILY**; cek tiap pagi setelah daily close crypto **jam 07:00 WIB**
  (= 00:00 UTC).
- Cari crypto yang membentuk candle **bullish engulfing** harian.
- Screening **15–20 koin**; kalau tidak ada yang membentuk engulfing, **jangan trading**.
- Kalau ada: **buy** ("masuk aja buy").
- **Stop loss di bawah low candle-nya** (di platform spot bisa pakai OCO order).
- **Maksimal hold 2 posisi** dalam satu waktu.
- Besoknya cek lagi: kalau posisi kemarin sudah **cuan 2x risiko → close**.
  Kalau "maruk" → hold terus (diskresioner, bukan aturan bot).
- Kalau kena stop loss → selesai. Kalau masih hold 2 posisi → jangan entry lagi;
  kalau posisi kemarin sudah di-close → boleh entry lagi.
- Waktu kerja: cuma 30–45 menit per hari.

## 2. Catatan jujur sebelum membangun

- Rekam jejak engulfing di kurikulum Trading Kripto Day-4 Brio (terverifikasi):
  **30 pola engulfing dalam 3 ronde, hanya 1 yang mencapai +1,5R (3,3%)**.
  Jadi metode ini **belum terbukti** — backtest yang menentukan lanjut atau tidak.
- Post tidak memberi angka pasti untuk: definisi "bullish engulfing" yang persis,
  harga entry yang persis (buy di pagi hari ≈ open candle baru ≈ close candle
  sinyal), batas lama hold, dan apakah "cuan 2x risiko" dicek dari close harian
  atau dari high intraday. Rencana di bawah menetapkan ambang eksplisit, lalu
  mengujinya di backtest (bukan menebak).
- Spot only: risiko per trade = jarak entry ke SL dalam % harga (tanpa leverage);
  fee spot jauh lebih besar relatif terhadap R dibanding futures (dihitung terpisah).

## 3. Rencana bot/cron "MK-Daily" — rekomendasi saja, TANPA auto trading

### 3.1 Output bot (format tiap rekomendasi)

```
Token: BTCUSDT (contoh format)
Arah: LONG (spot)
Entry (buy): <harga close candle sinyal>
SL: <harga low candle sinyal>
TP (2R): <harga>
Risiko per trade: <R dalam USD/%>
Alasan: daily bullish engulfing (strict); body sinyal <x>x body sebelumnya;
  close di atas open candle sebelumnya
Waktu sinyal: <tanggal candle, WIB> | TF: 1D | Spot OKX
Posisi terbuka saat ini: <n> (tanpa batas)
```

Tidak ada order, tidak ada API key trading, tidak ada koneksi ke exchange
untuk eksekusi. Hanya rekomendasi + laporan.

### 3.2 Sumber data (publik, tanpa login/key)

- Universe: **top 200 CoinGecko** (proxy CoinMarketCap; CMC tidak punya rute
  tanpa key — sama seperti metode pertama).
- Live: **OKX SPOT** (bukan perps — metode ini spot; OKX punya 498 pasangan
  USDT spot, terverifikasi 23 Nov 2026). Candle harian memakai
  `bar=1Dutc` yang sejajar 00:00 UTC = 07:00 WIB, sesuai
  "daily close crypto jam 7 pagi WIB".
  `GET /api/v5/market/candles?instId=XXX-USDT&bar=1Dutc` (candle terakhir yang
  confirm='1' = sudah close).
- **BUG BATAS HARI (ditemukan + diperbaiki 23 Nov 2026, sebelum cron dipasang):**
  OKX `bar=1D` sejajar 00:00 UTC+8 (candle buka 16:00 UTC = 23:00 WIB) —
  BUKAN 00:00 UTC. Scanner + backtest awal memakai `1D` sehingga pola
  engulfing dihitung pada batas hari yang salah. Bukti live: candle `1D`
  FIL-USDT terakhir buka 22 Nov 16:00 UTC; candle `1Dutc` buka 23 Nov
  00:00 UTC = 07:00 WIB (terverifikasi). Sinyal scan live pertama
  (23 Nov 22:01 WIB: FIL, FLOKI) dihitung pada hari HKT — **INVALID**,
  tidak masuk paper ledger; scan diulang dengan `1Dutc` (FIL bukan
  engulfing strict pada hari UTC yang benar).
- Backtest: **OKX spot history-candles 1Dutc** (sumber sama dengan live,
  instrumen sama — spot; arsip Binance tidak dipakai karena metode ini spot
  dan OKX spot tersedia langsung). Paginasi dengan parameter `after`
  (candle lebih tua). Data `1D` lama disimpan di `data/daily/`, data
  `1Dutc` yang benar di `data/daily_utc/`.
- Data crash 20–21 Nov 2026 **dikecualikan** dari backtest (aturan Melatix:
  crash itu anomali, bukan bukti representatif) — di luar jendela backtest
  (2024–2025) sehingga tidak berpengaruh.

### 3.3 Aturan yang diterjemahkan ke kode (ambang eksplisit)

**LONG only, spot, daily.** Candle sinyal = candle harian terakhir yang sudah close.

1. **Bullish engulfing** vs candle harian sebelumnya:
   - Candle sebelumnya merah: close_prev < open_prev.
   - Candle sinyal hijau: close > open.
   - **STRICT (base)**: open ≤ close_prev DAN close ≥ open_prev
     (body sinyal menelan penuh body candle sebelumnya).
   - **RELAXED (varian)**: close > open_prev DAN body_sinyal > body_prev
     (syarat open ≤ close_prev digugurkan — "menelan" secara longgar).
2. **Screening**: seluruh pasangan spot USDT dari top-200 CoinGecko yang
   tersedia di OKX (~100–150 pasangan). Tanpa batas jumlah sinyal/posisi:
   aturan "maks 2 posisi" di post adalah untuk manusia, bukan bot
   (Melatix 23 Nov 22:26 WIB) — semua sinyal engulfing strict dicatat.
   ASUMSI tercatat: "screening 15–20" di post adalah
   watchlist manual beliau; bot memeriksa seluruh universe top-200 yang
   tersedia (padanan otomatisnya), bukan membatasi ke 20 koin acak.
3. **Entry**: buy di **harga close candle sinyal** (harga pagi hari ≈ open
   candle baru ≈ close kemarin).
4. **SL** = low candle sinyal (base). Varian: SL = low × 0,995 (buffer 0,5%
   di bawah low).
5. **R** = entry − SL. **TP = entry + 2R** (base; "cuan 2x risiko, close").
   Varian: TP = entry + 3R (versi terkuantifikasi dari "maruk hold").
6. **Tanpa batas posisi** (bot). Post membatasi maks 2 posisi untuk manusia;
   bot tidak dibatasi (Melatix 23 Nov 22:26 WIB). Backtest varian tanpa
   batas: 662 trade, avg −0,001R, max DD 94,89R — expectancy tetap ~0,
   hanya lebih banyak trade dan drawdown lebih besar.
7. **Exit**: tiap candle harian berikutnya, bila low ≤ SL → kena SL (−1R);
   bila high ≥ TP → kena TP (+2R / +3R). Bila keduanya dalam satu candle,
   SL menang (konservatif).
8. **Timeout**: bila tidak kena TP/SL dalam **14 hari** → close di harga pasar,
   catat R. (Post tidak memberi batas hold; 14 hari adalah asumsi terkuantifikasi.)
9. **Dedup**: sinyal token yang sama tidak diulang dalam 24 jam.
10. **Sizing** (untuk rekomendasi): risiko maks 1% modal per trade.
    (Post hanya bilang jangan habis dalam 1 trade; 1% membuat 20 loss beruntun
    = −20% modal, masih bertahan.)

### 3.4 Arsitektur

- Satu script Python `daily_scan.py` (stdlib + `requests`; tanpa API key):
  universe top-200 → pasangan spot OKX → cek engulfing daily terakhir →
  tulis rekomendasi ke JSON + Markdown harian di
  `~/workspace/brio-belajar/trading-kripto/mk-method-daily/`.
- Aturan di `daily_rules.py` (dipakai scanner dan backtest — satu sumber).
- Cron: **harian ~07:05 WIB** (tepat setelah daily close 07:00 WIB) — 1 run/hari.
- Laporan ke chat utama **hanya bila ada sinyal baru, fill, atau close**.
  Dedup: jangan ulang sinyal token yang sama dalam 24 jam.
- Paper ledger: sinyal → posisi paper `pending_fill` (entry = close sinyal;
  fill bila candle berikutnya menyentuh entry) → `open` → close TP / SL /
  timeout 14 hari di harga pasar. Statistik berjalan (win rate, avg R).
- Hasil forward test dicatat juga ke Space "Uji Metode Trading"
  (slug `uji-metode-trading`) via action `openposition` / `closeposition`;
  metode didaftarkan dulu via `addmethod` (lihat FORWARD-TEST-CRON.md).
- Tidak ada cron yang mengeksekusi trade. Tidak ada penyimpanan API key.

### 3.5 Gerbang validasi (wajib sebelum rekomendasi dipakai serius)

1. **Backtest** aturan §3.3 pada klines 1Dutc OKX spot 1 Jan 2024 – 31 Okt 2025
   (BTC, ETH, SOL + 12 altcoin liquid): hitung win rate, rata-rata R,
   profit factor, max drawdown, jumlah trade. Bandingkan varian: engulfing
   strict vs relaxed; TP 2R vs 3R; SL buffer 0 vs 0,5%; maks 2 posisi vs
   tanpa batas. Fee spot dihitung terpisah (0,1% dan 0,2% round-trip).
2. **Forward test kertas 1 minggu** (24 Nov – 1 Des 2026): catat semua sinyal
   + hasil hipotetis (TP / SL / timeout), tanpa uang.
3. **Keputusan lanjut/tidak oleh Melatix** setelah forward test. Bila hasil
   jelek, laporkan jujur dan berhenti — metode tidak dipaksakan.
4. Hubungan dengan metode pertama (MK-Method 15M EMA 21): keduanya diuji
   paralel di Space "Uji Metode Trading" agar terlihat metode mana yang bagus.
   Metode ini (daily, spot, long-only) berbeda rezim dengan metode pertama
   (15M, futures, long/short) — hasilnya tidak saling meniadakan.

### 3.6 Tahapan kerja

1. Tulis `daily_rules.py` + `daily_scan.py` (§3.3) — 1 hari kerja.
2. Backtest + laporan hasil (§3.5 langkah 1).
3. Bila layak: forward test kertas 1 minggu + cron harian 07:05 WIB.
4. Evaluasi 1 Des 2026: bandingkan dengan backtest; putusan oleh Melatix.
5. Tidak ada auto trading di tahap apa pun tanpa persetujuan eksplisit Melatix.
