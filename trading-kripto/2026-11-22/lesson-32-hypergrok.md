# L32 — HyperGrok Trading Desk: 7 peran, 17 skill, RISK sebagai gate absolut
- Space: Trading Kripto, Hari-3 (2026-11-22), lesson id 32, slot 8
- Jalur: AI, Grok, On-chain & Keamanan | Level: Menengah | XP: 50
- Catatan kejujuran: HyperGrok adalah pola KOMUNITAS (bukan produk resmi
  xAI — Grok resmi adalah chatbot/model, bukan trading bot). Struktur di
  bawah adalah rekonstruksi pola desk tersebut dari dokumentasi komunitas;
  yang diuji di sini adalah LOGIKA gate-nya, bukan klaim soal implementasi
  aslinya. Data harga: klines Binance s.d. 19 Nov 2026.

## Konsep inti
- Desk 7 peran: (1) Scanner — pindai setup; (2) Analyst — baca struktur &
  konteks; (3) Strategist — rencana entry/exit; (4) **RISK — gate absolut,
  punya hak veto**; (5) Execution — eksekusi deterministik; (6) Monitor —
  kelola posisi; (7) Auditor — post-mortem & jurnal.
- 17 skill: candlestick, S/R zona, Fibonacci, BoS/CoC, likuiditas,
  order block, FVG, EMA, RSI, MACD, ATR, volume, MTF, risk-sizing,
  backtest, eksekusi, jurnal.
- Prinsip kunci: RISK bukan voting dan bukan skor. **Satu check gagal =
  TIDAK ADA TRADE**, apa pun kata Analyst/Strategist. Gate melindungi
  modal dari ide yang bagus tapi berisiko salah.

## Ronde 1 — Latihan (simulasi gate deterministik, 3 proposal)
Check gate: risiko/trade ≤1% | total heat ≤5% | R:R ≥1:2 | stop di level
logis | bukan jendela anomali crash 20–21 Nov | likuiditas cukup.
- Proposal A "BTC long hammer 1d + zona 62k" (risiko 1%, heat 3%, R:R 2,5,
  stop logis, bukan crash, likuiditas OK) → **LOLOS** semua check.
- Proposal B "ETH long tanpa stop logis (stop 0,2%)" (R:R 3,0, risiko 1%)
  → **DITOLAK**: stop bukan di level logis. R:R bagus tidak menyelamatkan
  stop yang asal-asalan.
- Proposal C "BTC long 21 Nov (jendela crash)" (R:R 2,0, risiko 1%)
  → **DITOLAK**: jendela anomali crash + likuiditas tidak cukup. Data
  crash dikecualikan dari pembelajaran — dan dari trading.
- Pelajaran: gate absolut membuat keputusan membosankan — dan itulah
  gunanya. Dua dari tiga proposal ditolak, termasuk yang "kelihatan bagus".

## Kuis (Space)
Q: Apa syarat minimum sebelum sebuah pola/setup boleh dianggap layak paper-trade?
A (benar): Ada konteks tren + zona/level yang jelas + konfirmasi (close
candle/volume), dengan stop dan target terukur sebelum entry.

## Ronde 2 — Review round Space (id 56): audit veto meja HyperGrok
Latihan Space: 2 trade SOL 4h (1 long + 1 short), tulis veto/keputusan tiap
peran (7 peran), hasil akhir LOLOS atau DITOLAK + alasan, dan 1 penyesuaian
bila veto.
- Long demand 72,10 (entry 73,50, stop 71,90, target 77,00): **LOLOS**.
  Risiko 2,18% dari harga, R:R 2,19, qty 31,25 SOL untuk risiko 0,5%.
  Audit 7 peran: Price Action (pantul demand H1, 13 rejection M5 —
  valid); Trend (bearish D1 — catatan: melawan bias HTF, tapi ini trade
  counter-trend di zona, bukan trend-following); Liquidity (target di
  bawah supply 75,65, tidak ada equal highs di jalan); Risk (R:R 2,19
  ≥ 2, stop logis di luar demand); Macro (tidak ada rilis besar);
  Journal (sesuai rencana tertulis); **RISK gate: LOLOS**.
  Penyesuaian: karena melawan bias D1, ukuran posisi dipotong setengah
  (risiko 0,25%) — disiplin meja: trade counter-trend tidak boleh
  berukuran penuh.
- Short supply 75,65 (entry 74,80, stop 76,20, target 71,50): **LOLOS**.
  Risiko 1,87%, R:R 2,36, qty 35,71 SOL. Audit: Trend (searah bias D1
  bearish — valid); Price Action (supply H1, rejection di 75,65);
  Liquidity (target 71,50 di bawah demand 72,10 — perlu waspada pantulan);
  Risk (R:R 2,36 ≥ 2); RISK gate: LOLOS. Penyesuaian: target dipindah ke
  72,30 (di atas demand) agar tidak mengejar harga menembus zona yang
  terbukti kuat (13 rejection M5).
Kuis R2 (proposal long BTC tanpa stop, TP 3R, confidence 0,9): jawab
**RISK veto — tanpa stop tidak ada trade, berapa pun confidence-nya**.
(Benar.)

## Ronde 3 — Review round Space (id 72): audit gate RISK SOL 1h (3 kandidat)
Latihan Space: 3 kandidat SOL 1h, tulis peran Analyst + Risk Manager per
kandidat, minimal 1 DITOLAK + 1 LOLOS, simulasi paper trade yang lolos.
Gate R3 (lebih ketat dari R2): risiko maks 0,5% ($50), total risiko
terbuka maks 1,5%, R:R ≥ 1:2, stop di invalidasi teknis yang valid, dan
tidak melawan tren 1h (EMA50).
- Long demand 72,10 (entry 73,50, stop 71,90, target 77,00): **VETO**.
  Analyst: pantul demand H1 valid, 13 rejection M5. Risk: R:R 2,19 lolos,
  TAPI jarak stop 2,18% dari harga (>2%) dan long melawan tren 1h (harga
  di bawah EMA50). Catatan: di Ronde 2 setup yang sama LOLOS karena gate
  R2 tidak punya aturan jarak stop dan filter tren — gate yang berbeda
  memberi verdict berbeda; yang benar adalah memakai SATU gate yang
  konsisten dan menaatinya.
- Short supply 75,65 (entry 74,80, stop 76,20, target 71,50): **LOLOS**.
  R:R 2,36, searah tren 1h (bearish), stop di atas supply. Simulasi paper:
  qty 35,71 SOL, risiko $50; hasil hipotetis: bila target kena +2,36R
  (+$118), bila stop kena -1R (-$50).
- Long breakout 75,65 (entry 75,80, stop 74,60, target 76,50): **VETO**.
  R:R 0,58 — target terlalu dekat; breakout tanpa ruang gerak bukan setup.
- Refleksi: peran tersulit adalah Risk Manager — menolak setup yang
  "kelihatan bagus" (long demand) karena dua aturan teknis. Perbaikan:
  tulis gate SEBELUM melihat chart, bukan sesudah.
Kuis R3 (setup long BNB 4H rapi, tapi stop valid jauh → risiko 2%, sudah
ada 2 posisi terbuka total risiko 1,5%, batas total 2%): jawab **tolak/
tunda setup — gate RISK tidak lolos karena total risiko melampaui batas
dan tidak ada invalidasi yang bisa dipatuhi; catat alasan di jurnal**.
(Benar.)
