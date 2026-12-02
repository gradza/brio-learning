# Riset SnapTrader.ai + Rencana Build Alat Serupa (Entry + Exit)

Per 25 Nov 2026, 05:00 WIB — tugas Melatix 23 Nov 18:46 WIB.
Riset/studi saja. TIDAK daftar/berlangganan berbayar, TIDAK live trading, paper/testnet saja.

## 0. Gate kurikulum — LULUS

Verifikasi dashboard live Space Trading Kripto (`getDashboard`, 25 Nov 05:00 WIB):
- **completedTotal 64/64 (100%), masteredTotal 64, level Expert 100%, XP 11.200, streak 5**
- Riwayat: 20 Nov 8/8, 21–23 Nov 16/16/hari, 24 Nov 8/8. Hari ini (25 Nov) tidak ada pelajaran baru (todayTotal 0) — kurikulum SELESAI.
- Semua 8 track 8/8. Gate prasyarat cron ini terpenuhi, studi boleh jalan.

## 1. Apa itu SnapTrader.ai (snaptrader.ai)

Platform AI analisis chart berbasis **screenshot**: upload screenshot chart → AI memberi trade plan
(entry, exit, risk management). Klaim situs (25 Nov 2026, dibaca langsung dari homepage):

- Tagline: "Trade like a pro, without the guru." / "AI-powered chart analysis that delivers
  actionable trade plans based on proven patterns, not personalities."
- Cara kerja (3 langkah): 1) Upload chart (atau hubungkan platform trading), 2) AI scan pola
  + level support/resistance dalam hitungan detik, 3) terima trade plan (entry, exit, risk).
- Klaim angka di homepage: 4.8/5 dari 289+ review, 8.500+ trader aktif, 1 jt+ chart dianalisis,
  analisis <3 detik, user rating 4.1. **Angka-angka ini klaim situs sendiri, tidak terverifikasi
  independen — jangan dipakai sebagai bukti.**
- Fitur: Pattern Detection (contoh: Cup & Handle, confidence 94%, TF 4H), mode Scalp & Swing,
  Pre-Trade Calculator (position sizing), jurnal trade, Learning Center, AI Trading Mentor,
  komunitas trading, aplikasi iOS (SnapTrader Pro).
- Pasar: crypto, forex, saham, komoditas, CFD. Input: screenshot chart dari platform apa pun
  (TradingView, MT4/MT5, Binance, dsb.) — tidak ada koneksi akun/broker untuk analisisnya.
- **Tidak ada klaim akurasi terverifikasi** di homepage (tidak ada win rate / backtest audit
  yang bisa dicek). Tidak ada free tier yang jelas di homepage.

### Harga (per review independen ai-tradingtools.com, Jan 2026; homepage menampilkan $8.33/bln tahunan)
- Bulanan **$19.99/bln**, tahunan **$99.99/thn** (≈ $8.33/bln, hemat 58% klaim situs).
- Yang didapat: unlimited analisis chart, mode swing+scalp, risk management lanjutan,
  jurnal, learning center, priority support.

### Penilaian independen — JANGAN tiru mentah-mentah
- Review ai-tradingtools.com (Jan 2026): rating keseluruhan **2.5/5**; **Trustpilot 2.2/5**
  (review terbatas). Keluhan utama: sinyal tidak konsisten ("no better than random" menurut
  pengguna), TP dilaporkan tidak pernah tercapai, kerugian konsisten, support sulit dihubungi
  untuk refund. Yang disukai: harga murah, antarmuka sederhana, ada aplikasi mobile.
- Perbandingan di review yang sama: SnapTrader kalah dari ChartSnipe (punya free tier,
  5+ mode analisis, analisis smart money + berita harian).
- **Pelajaran untuk kita:** produk sejenis yang hanya mengandalkan "AI baca screenshot"
  tanpa validasi kuantitatif cenderung mengecewakan pengguna. Alat kita harus punya
  **gate angka yang bisa diuji** (backtest + forward test), bukan sekadar narasi AI.

Sumber: https://snaptrader.ai (dibaca 25 Nov 2026), https://ai-tradingtools.com/reviews/snaptrader-ai

## 2. Referensi pembanding yang lebih sehat: Snap & Trade (open source)

Proyek open-source Kirby54, rilis v2.1.0, 12 Nov 2026 — https://github.com/Kirby54/Snap-Trade
(artikel: https://dev.to/kirby54/today-i-released-snap-trade-210-an-open-source-claude-skill-that-turns-a-screenshot-of-any-188)

- Input sama: paste screenshot chart dari platform apa pun, market & timeframe apa pun.
- Output: LONG / SHORT / NO TRADE + entry, SL, TP1, TP2, invalidation + **confluence score
  /5** (tren, level, candle, momentum, volume) — bukan klaim win rate palsu.
- **Desain kunci yang patut ditiru: LLM tidak pernah menghitung.** Script Python terpisah
  memeriksa setiap plan dan **menolak apa pun di bawah 1.5R** (contoh: short breakdown
  Nasdaq-100 yang hanya membayar 0.91R ditolak, diganti limit entry di retest).
- Position sizing dari akun + % risiko; jurnal backtest (win rate, avg R, profit factor,
  losing streak); 324 test, CI Linux/Windows/macOS; stack Python stdlib + Claude skills.
- Jujur soal keterbatasan: belum ada track record terbukti, backtest bias-free sedang jalan
  di FX Replay, hasil (termasuk kerugian) akan masuk README; tidak pernah order tanpa
  persetujuan eksplisit; modul live-data baru mencakup saham AS.
- Pesaing sejenis lain: SnapPChart (snappchart.app) — grader setup A+ s.d. F, entry/stop/target
  + "bear case" (alasan trade bisa gagal), 2 analisis gratis seumur hidup. Pola yang sama:
  **grader, bukan signal feed** — tidak scan pasar, tidak pasang order, tidak prediksi candle.

## 3. Perbandingan pendekatan input

| Pendekatan | Kelebihan | Kekurangan | Verdict |
|---|---|---|---|
| **A. Screenshot chart** (SnapTrader, Snap & Trade) | Input paling mudah bagi manusia; platform-agnostik; cocok untuk "cek setup yang sedang dilihat" | Data tidak presisi (harga dibaca dari piksel/OCR — rawan salah baca); tidak bisa backtest massal; tidak bisa scan banyak token; hasil LLM tidak deterministik | Bagus untuk UX, buruk untuk validasi |
| **B. Data OHLCV via API (Binance/OKX/MEXC, CCXT)** | Presisi penuh, bisa backtest ribuan trade, bisa scan puluhan token tiap 15 menit, deterministik & dapat diaudit | Butuh kode + koneksi API; tidak "melihat" chart seperti manusia (tapi semua info chart ada di OHLCV) | **Paling masuk akal untuk kita** |
| **C. Data TradingView** | Chart paling familiar; indikator bawaan lengkap | Tidak ada API publik resmi untuk ambil data kline (butuh scraping/unofficial — rapuh, melanggar ToS); Pine Script terpisah | Hindari sebagai sumber data utama |
| **D. Hybrid: API + screenshot opsional** | Analisis kuantitatif dari data + lampiran screenshot untuk konteks visual/manusia | Kompleksitas ganda | Opsi fase 2, bukan MVP |

**Keputusan: pendekatan B (data OHLCV via API) sebagai inti; screenshot (A) hanya sebagai
input opsional di fase lanjut.** Alasan: kita SUDAH punya pipeline ini dan SUDAH terbukti
jalan — scanner MK-method (`mk-method/mk_method_scan.py`, `mk-method-mtf/mtf_scan.py`)
mengambil kline OKX publik tiap 15 menit, menghitung EMA 21 + ATR, mengeluarkan sinyal
entry/SL/TP1/TP2, dan dicatat di paper ledger. Pendekatan screenshot akan mengulang dari
nol dengan presisi lebih rendah dan tanpa kemampuan backtest.

Catatan teknis dari pengalaman sendiri (kurikulum L63, 24 Nov): Binance testnet API
**geo-blocked dari VM** (NetworkError ke testnet.binance.vision); OKX API publik
**bisa diakses** dan sudah dipakai scanner MK-method untuk data live. Jadi sumber data
utama: **OKX public REST (tanpa key)** untuk kline; CCXT untuk abstraksi multi-exchange
(Binance/MEXC bila akses memungkinkan dari mesin lain).

## 4. Sinyal yang dipakai — dari kurikulum Trading Kripto (64 topik)

Alat ini harus memakai sistem yang SUDAH dipelajari + SUDAH diuji, bukan menebak sinyal baru:

- **Bias HTF → zona MTF → timing LTF** (top-down; L56/L62): jangan trade LTF melawan bias HTF.
- **Struktur pasar:** BoS (lanjutan), CoC/CHoCH (awal reversal), liquidity sweep/stop hunt,
  order block, FVG (data jujur: 71–76% FVG terisi penuh — Stoic).
- **S/R + Fibonacci:** zona (bukan garis), S/R flip, konfluensi 3 lapis (Fib + S/R + trendline),
  retracement golden zone 0,618–0,786, extension 127,2/161,8/261,8 untuk target.
- **Indikator minimalis:** EMA 9/21 (tren pendek), EMA 50/200 (rezim), RSI(14) momentum,
  ATR(14) untuk jarak stop (1,5–2× ATR), volume + Volume Profile (POC/VAH/VAL),
  funding rate & OI sebagai konteks derivatif.
- **Risk management (aturan keras kurikulum):** risiko maks 1% akun/trade, R:R min 1:2,
  SL di level logis (tidak pernah digeser menjauhi posisi), TP bertingkat + trailing setelah 2R,
  total heat ≤5–6%, daily loss limit 3–5%, kill-switch −2R harian.
- **Aturan 30 trade (L62):** sebuah sistem TIDAK boleh dinilai sebelum 30 closed trade.
  Ini berlaku juga untuk alat ini: rekomendasi tanpa 30-trade forward test = opini, bukan sistem.

**Yang TIDAK dipakai dari SnapTrader:** skor "confidence 94%" tanpa dasar, klaim pola tanpa
backtest, dan klaim akurasi tanpa audit. Setiap rekomendasi alat kita harus bisa dilacak ke
aturan tertulis + angka backtest.

## 5. MVP — bentuk minimal yang layak

**"Brio Trade Advisor" (nama kerja) — CLI + laporan markdown, rekomendasi saja, TANPA auto trading.**

Input MVP:
- Simbol + timeframe (default: scan watchlist futures OKX, top gainers/losers vol 24j > $5M —
  screening MK-method yang sudah terbukti jalan) ATAU satu simbol yang diminta Melatix.
- Timeframe: 15M untuk timing, 1H untuk filter MTF (EMA 50), 4H/D1 untuk bias HTF.

Pipeline MVP (per token, per run):
1. Ambil kline OKX (15M/1H/4H) via CCXT/REST publik — tanpa API key.
2. Hitung: EMA 21/50/200, ATR(14), swing high/low, zona S/R terdekat, FVG, RSI(14),
   struktur (HH/HL/LH/LL, BoS/CoC), volume relatif.
3. Skor konfluensi /5 (tren, level, candle, momentum, volume) — meniru Snap & Trade,
   tapi tiap komponen punya definisi terukur.
4. Gate deterministik (script Python, BUKAN LLM): tolak bila R:R < 1,5 (atau < 2 untuk
   standar kurikulum), tolak bila setup melawan bias HTF, tolak bila tidak ada konfluensi
   minimal. Bila lolos → LONG/SHORT + entry (limit), SL (level logis / 1,5–2× ATR),
   TP1 (2R), TP2 (3R atau extension Fib 161,8%), invalidation, dan "bear case"
   (alasan setup bisa gagal — meniru SnapPChart).
5. Position sizing: dari ukuran akun + % risiko (input Melatix) → ukuran posisi & risiko USD.
6. Output: satu file markdown per run + baris di paper ledger (sama format dengan
   `mk-method/signals-*.md` + `paper_ledger.json`) agar bisa di-forward-test dan dievaluasi.

Yang TIDAK ada di MVP: upload screenshot, web UI, auto order, sinyal real-time push,
multi-exchange live, machine learning. Semua itu fase 2+.

## 6. Stack yang masuk akal

- **Python 3** (sudah dipakai semua scanner MK-method) + **CCXT** (REST publik OKX/Binance/MEXC,
  tanpa key untuk data pasar) + **pandas/numpy** untuk indikator.
- **Reuse langsung:** `mk-method/mk_rules.py` (aturan entry/SL/TP), `mk_method_scan.py`
  (loop scan + ledger), `mtf_scan.py` (filter MTF 1H EMA 50), `backtest.py` / `screened_backtest.py`
  (backtest Jan–Okt 2025, 15 simbol, kline Binance nyata) — alat ini = generalisasi scanner
  MK-method dari 1 metode (EMA 21) ke sistem konfluensi penuh kurikulum.
- **Freqtrade:** cocok untuk backtest strategi + dry-run bila nanti mau mode bot, tapi
  **tidak wajib untuk MVP** — MVP adalah advisor (rekomendasi), bukan eksekutor. Freqtrade
  dipakai di fase bot, bukan fase advisor. (Kurikulum L-track Bot sudah mengajarkan
  IStrategy + dry-run; tinggal pakai bila diperlukan.)
- **Validasi:** backtest dulu (reproduksi baseline MK-method: screened PF 1,264, avg +0,162R
  di 15 simbol Jan–Okt 2025 — itu patokan yang harus dikalahkan atau disamai), lalu
  forward test paper 1 minggu (cron 15 menit, seperti MK-method), evaluasi setelah 30 closed
  trade. JANGAN klaim apa pun sebelum evaluasi.
- **Screenshot (fase 2, opsional):** bila Melatix tetap mau input screenshot, tambahkan
  modul terpisah: vision model membaca chart → ekstrak level/harga → **tetap lewat gate
  Python yang sama** (LLM tidak menghitung, meniru Snap & Trade). Butuh akses vision model
  + OCR harga; presisi harus diuji terhadap data API sebelum dipakai.

## 7. Apakah layak jadi proyek lanjutan? — YA, dengan syarat

- **Layak** karena: (a) intinya sudah 70% jadi — scanner + backtest + ledger MK-method
  adalah fondasi yang sama; (b) kurikulum 64/64 memberi sistem sinyal yang koheren dan
  teruji-jujur; (c) ada referensi open-source sehat (Snap & Trade) untuk ditiru desainnya;
  (d) kebutuhan nyata: Melatix butuh alat rekomendasi entry+exit, bukan sekadar belajar teori.
- **Syarat:** (a) tetap rekomendasi saja — tanpa auto trading sampai gerbang live
  (Fase 0 arsitektur bot sudah didesain, ditunda Melatix 24 Nov); (b) setiap sinyal harus
  lolos gate R:R + konfluensi + 30-trade rule; (c) hasil forward test dilaporkan jujur,
  termasuk kerugian (pelajaran dari SnapTrader: klaim tanpa bukti = produk gagal);
  (d) jangan bangun UI/web dulu — CLI + markdown cukup sampai sinyalnya terbukti.
- **Hubungan dengan own-method v1/v2 (cron 25 Nov 07:00):** own-method adalah SISTEM
  tradingnya; alat ini adalah KEMASAN/ANTARMUKA di atas sistem itu (scanner → rekomendasi
  → ledger → evaluasi). Bangun alat ini SETELAH own-method v1 selesai, memakai v1 sebagai
  mesin sinyal pertama, lalu v2 (exit R/S + Fibo) sebagai modul exit alternatif. Jangan
  mendahului own-method — urutan: v1 (07:00 hari ini) → advisor MVP di atas v1 → v2.

## 8. Rencana build konkret (usulan, butuh persetujuan Melatix sebelum coding)

| Fase | Isi | Estimasi | Gate |
|---|---|---|---|
| 0 | Own-method v1 selesai (cron 07:00 hari ini) — mesin sinyal pertama | — | v1 terdaftar di Space Uji Metode Trading |
| 1 — MVP advisor | Generalisasi scanner MK-method → konfluensi /5 + gate R:R + output markdown + ledger; watchlist OKX top gainer/loser | 1–2 hari kerja agen | Backtest vs baseline MK-method (PF 1,264) |
| 2 — Forward test | Cron 15 menit, paper ledger, evaluasi setelah 30 closed trade | 1 minggu berjalan | Evaluasi jujur (lanjut / revisi / hentikan) |
| 3 — (opsional) Screenshot | Modul vision: screenshot → level/harga → gate Python yang sama | setelah fase 2 terbukti | Presisi ekstraksi ≥ data API pada uji banding |
| 4 — (opsional) Web UI | Tampilan sederhana (Space / halaman) untuk rekomendasi harian | setelah fase 2 terbukti | Hanya bila Melatix minta |

**Tidak dilakukan sekarang:** daftar/berlangganan SnapTrader.ai (tidak perlu — riset cukup dari
situs publik + review independen), live trading, akun exchange baru, API key apa pun.

## 9. Temuan kunci (ringkas)

1. SnapTrader.ai = upload screenshot chart → trade plan entry/exit; $19.99/bln ($99.99/thn);
   klaim 4.8/5 & 1 jt+ chart (tidak terverifikasi); review independen 2.5/5, Trustpilot 2.2/5 —
   sinyal dilaporkan tidak konsisten, TP tidak tercapai.
2. Desain yang benar untuk ditiru ada di proyek open-source Snap & Trade: skor konfluensi /5,
   **LLM tidak menghitung — script Python menolak plan < 1.5R**, jurnal backtest jujur.
3. Pendekatan terbaik untuk kita: **data OHLCV via API (OKX publik, CCXT)** — presisi,
   bisa backtest, sudah terbukti jalan di scanner MK-method. Screenshot hanya opsional fase 2.
4. MVP = advisor CLI + markdown (entry/SL/TP1/TP2/invalidation/bear case + sizing), reuse
   scanner + backtest MK-method, gate R:R + konfluensi + aturan 30 trade.
5. Layak jadi proyek lanjutan SETELAH own-method v1 (07:00 hari ini) — alat ini kemasan di
   atas sistem own-method, bukan proyek tandingan.
