# L40 — joipdev/GrokBot: analis JSON → risk engine deterministik → eksekusi
- Space: Trading Kripto, Hari-3 (2026-11-22), lesson id 40, slot 16
- Jalur: AI, Grok, On-chain & Keamanan | Level: Menengah | XP: 50
- Catatan kejujuran: GrokBot adalah pola KOMUNITAS (repo joipdev/GrokBot),
  bukan produk resmi xAI. Yang dipelajari di sini adalah ARSITEKTURNYA:
  pemisahan analis (menghasilkan sinyal JSON) dari risk engine
  (deterministik, tanpa model call) dan eksekusi. Bukan klaim soal
  profitabilitas repo tersebut. Data: klines Binance s.d. 19 Nov 2026.

## Konsep inti
- Arsitektur 3 lapis: (1) **Analis** — membaca market, mengeluarkan sinyal
  JSON terstruktur: {id, side, setup, entry, stop, confidence, rr,
  risk_pct, crash_window}. Analis boleh "beropini" (confidence, setup).
  (2) **Risk engine deterministik** — hanya aturan if/then, tanpa model
  call: tolak bila confidence < 0,6 ATAU R:R < 1:2 ATAU risiko > 1% ATAU
  setup tak dikenal ATAU jendela anomali. Bila lolos, hitung qty =
  (akun × 1%) ÷ jarak stop. (3) **Eksekusi** — order limit/stop sesuai
  JSON yang sudah lolos gate; tidak ada diskresi di lapis ini.
- Kenapa dipisah: analis bisa salah (model bisa halusinasi), tapi risk
  engine tidak bisa "yakin berlebihan" — ia hanya memeriksa angka. Satu
  bug di analis tidak boleh bisa menghabiskan akun; gate-lah yang
  menjamin itu.
- Aturan keras dari kurikulum: eksekusi live HANYA setelah validasi
  (backtest berbiaya → walk-forward → paper/testnet berminggu-minggu),
  dan tidak pernah dengan uang asli tanpa persetujuan eksplisit.

## Ronde 1 — Latihan (simulasi engine deterministik, akun $10.000, Python)
Kode engine ada di analisis-lesson-25-40.py (fungsi risk_engine) — dijalankan di sini,
hasilnya:
- Sinyal G1 (long ETH, setup hammer+zona, entry 1.757,32, stop 1.709,37,
  confidence 0,72, R:R 2,5, risiko 1%): **EKSEKUSI**, qty 2,0855 ETH.
  Order: stop 1.709,37, TP1 1.805,27, TP2 1.853,22.
- Sinyal G2 (long BTC, entry 61.986,73, stop 61.943,99, confidence 0,55,
  R:R 1,2): **TOLAK** — confidence < 0,6 DAN R:R < 1:2. Ini setup L29
  yang memang tidak valid (stop 0,07%).
- Sinyal G3 (short BTC, setup choch-ltf, entry 65.010, stop 65.200,
  confidence 0,81, R:R 2,2): **EKSEKUSI**, qty 0,5263 BTC.
- Pelajaran: engine tidak menilai "apakah analisanya bagus" — ia hanya
  menegakkan batas. G2 ditolak bukan karena analisanya salah, tapi karena
  angkanya tidak memenuhi syarat. Pemisahan ini membuat sistem bisa
  diaudit: setiap penolakan punya alasan yang tercatat.

## Kuis (Space)
Q: Apa syarat minimum sebelum sebuah pola/setup boleh dianggap layak paper-trade?
A (benar): Ada konteks tren + zona/level yang jelas + konfirmasi (close
candle/volume), dengan stop dan target terukur sebelum entry.

## Ronde 2 — Review round Space (id 62): GrokBot JSON — 3 sinyal SOL
Latihan Space: tulis 3 sinyal JSON (lengkap, tanpa stop, risiko 2%),
jalankan risk engine deterministik (risiko maks 0,5%, R:R ≥ 1:2, wajib
stop), catat keputusan + qty. Momen: pantul demand H1 SOL 72,10.
- Sinyal A (lengkap): long, entry 73,50, stop 71,90, TP 77,00,
  confidence 0,78, R:R 2,19, risiko 0,5% → **EKSEKUSI, qty 31,25 SOL**.
- Sinyal B (tanpa stop): long, entry 73,50, TP 77,00, confidence 0,78
  → **TOLAK — tanpa stop-loss**. Alasan: tanpa stop, risiko tidak
  terdefinisi; tidak ada trade yang boleh jalan.
- Sinyal C (risiko 2%): long, entry 73,50, stop 71,90, TP 77,00,
  confidence 0,78, risiko 2,0% → **TOLAK — risiko 2,0% > 0,5%**.
  Perbaikan: turunkan ukuran posisi ke 0,5% (qty 31,25) lalu jalankan
  ulang — sinyalnya sama, ukurannya yang salah.
- Pelajaran: risk engine tidak menilai "apakah arahnya benar" — ia
  menilai apakah sinyalnya LENGKAP dan ukurannya AMAN. Dua dari tiga
  sinyal ditolak bukan karena arahnya salah, melainkan karena
  strukturnya tidak memenuhi aturan. Itulah gunanya gate deterministik:
  ia menolak kesalahan yang manusia cenderung maafkan.
Kuis R2 (sinyal long ETH, confidence 0,85, R:R 2,5, tapi tanpa stop):
jawab **TOLAK — tanpa stop tidak ada trade, berapa pun confidence-nya**.
(Benar.)

## Ronde 3 — Review round Space (id 78): GrokBot JSON SOL 1h — engine kaku
Latihan Space: 2 momen SOL 1h (1 breakout + 1 rejection), tulis JSON
analis (pair, arah, entry, stop_loss, take_profit, timeframe,
waktu_valid, alasan, confidence), lalu jalankan risk engine deterministik:
tolak bila field kosong/tidak logis, R:R < 2, harga sudah bergerak >0,8%
dari entry, atau stop loss lebih lebar dari 1,5% entry. Hasil (19 Nov):
- Sinyal A (breakout supply 75,65): long, entry 75,80, stop 74,60, TP
  78,20, confidence 0,88. Harga saat evaluasi 76,90 → **TOLAK**:
  harga sudah bergerak 1,45% dari entry (>0,8%) DAN stop lebih lebar
  dari 1,5% entry. Insting berkata "confidence 0,88, ambil saja" —
  engine berkata tidak: entry sudah basi, R:R dari harga sekarang sudah
  rusak.
- Sinyal B (rejection demand 72,10): long, entry 73,50, stop 71,90, TP
  77,00, confidence 0,78. Harga saat evaluasi 73,60 (masih segar) →
  **TOLAK** juga: stop loss 2,18% dari entry, lebih lebar dari batas
  engine 1,5%. Perbaikan yang dibutuhkan: stop yang logis (di bawah
  demand 72,10) tidak muat dalam batas 1,5% — jadi jawabannya BUKAN
  mengecilkan stop ke level yang tidak logis, melainkan **melewatkan
  setup ini**. Ketegangan antara "stop logis" dan "batas lebar stop"
  diselesaikan dengan tidak trade, bukan dengan memaksakan angka.
- Aturan deterministik yang paling sering menyelamatkan: **batas
  kesegaran entry (0,8%)** — ia mencegah mengejar harga yang sudah
  bergerak, kesalahan yang paling sering dibuat manusia saat confidence
  terlihat tinggi.
Kuis R3 (GrokBot long BTC entry 67.000, SL 66.500, TP 68.500, confidence
0,92; harga saat evaluasi 67.900): jawab **tolak/batalkan setup — entry
sudah terlewati >0,5% dan R:R dari harga sekarang sudah di bawah 1,5;
tunggu analisis JSON baru**. (Benar.)
