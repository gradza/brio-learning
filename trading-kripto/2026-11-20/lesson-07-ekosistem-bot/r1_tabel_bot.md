# Pelajaran 7 — Putaran 1: Perbandingan Ekosistem Bot Open Source

Space: Trading Kripto · 2026-11-20 · Jalur: Bot, Backtesting & Eksekusi
Kuis putaran 1: library open source apa yang menyediakan antarmuka universal untuk 100+ exchange kripto?
Jawaban: indeks 0 — **CCXT**.

## Tabel perbandingan

| Bot / Library | Bahasa | Fungsi utama | Cocok untuk strategi apa | Risiko utama |
|---|---|---|---|---|
| **CCXT** | JavaScript, Python, PHP, C#, Go, Java, Rust | Library antarmuka universal: satu API (`fetchTicker`, `fetchOHLCV`, `createOrder`, …) untuk 100+ exchange; juga CCXT Pro untuk WebSocket | Semua strategi yang butuh koneksi multi-exchange — market-making, arbitrase, eksekusi, pengambilan data; fondasi untuk bot buatan sendiri | Bukan bot siap pakai: tidak ada strategi, backtest, atau risk management bawaan. Salah pakai (mis. `createOrder` tanpa cek saldo/limit) langsung berisiko. Rate limit tiap exchange berbeda — harus diatur sendiri (`enableRateLimit`) |
| **Freqtrade** | Python | Bot trading lengkap: tulis strategi (pandas), unduh data historis, backtest, hyperopt (optimasi parameter dengan ML), dry-run / live, kontrol via Telegram & WebUI | Strategi berbasis indikator/technical (trend-following, mean-reversion) di spot & futures; cocok untuk yang mau backtest serius sebelum live | Overfitting lewat hyperopt — parameter "terbaik" di backtest bisa gagal out-of-sample. Live trading butuh API key; salah konfigurasi leverage/futures bisa rugi besar. Dokumen resmi tegas: mulai dari Dry-run |
| **Jesse** | Python | Framework riset + trading: backtesting cepat (dengan candle impor), optimasi, live trading, dan "Jesse AI" — fokus pada kualitas backtest dan paper trading | Strategi yang butuh validasi statistik ketat sebelum live; riset strategi, walk-forward, dan trading dengan risk management terstruktur | Komunitas & dukungan exchange lebih kecil dari Freqtrade; strategi harus ditulis dalam framework-nya (tidak sembarang script). Risiko sama: backtest bagus ≠ live bagus |
| **Hummingbot** | Python | Bot market-making & arbitrase: menyediakan likuiditas di banyak exchange/DEX, strategi market-making, arbitrase, dan AMM; berbasis connector | Market-making (pasang bid/ask dua sisi), arbitrase antar-exchange, dan penyediaan likuiditas — strategi yang hidup dari spread & volume, bukan arah harga | Inventory risk: menahan aset yang harganya jatuh selama market-making. Kompleks: butuh modal di banyak venue, manajemen inventory, dan monitoring; bukan untuk trend-following sederhana |
| **OctoBot** | Python | Bot trading open source dengan antarmuka web, strategi bawaan, backtesting, dan mode paper trading; bisa dipakai tanpa coding untuk strategi dasar | Pemula yang mau bot siap pakai dengan UI: strategi berbasis indikator sederhana, DCA, dan paper trading sebelum live | Strategi bawaan bersifat generik — performa tidak terjamin; kemudahan UI bisa membuat pemula lompat ke live tanpa memahami strategi. Sama seperti semua bot: butuh API key yang dijaga |

## Catatan dari dokumentasi resmi (dibaca 2026-11-20)

- **CCXT** (docs.ccxt.com): "A unified trading library for 100+ cryptocurrency and prediction-market exchanges — one API in JavaScript, Python, PHP, C#, Go, Java and Rust." Contoh: `new ccxt.binance()` lalu `fetchTicker('BTC/USDT')` — bentuk respons seragam di semua exchange.
- **Freqtrade** (freqtrade.io): "free and open source crypto trading bot written in Python… contains backtesting, plotting and money management tools as well as strategy optimization by machine learning." Peringatan resmi: "Always start by running a trading bot in Dry-run and do not engage money before you understand how it works."
- **Jesse** (jesse.trade): framework riset/backtest Python; penekanan pada backtest yang cepat dan dapat diandalkan.
- **Hummingbot** (hummingbot.org): open source, fokus market-making & arbitrase lintas CEX/DEX.
- **OctoBot** (octobot.cloud / github OctoBot): bot Python dengan WebUI, strategi bawaan, dan paper trading.

## Kesimpulan putaran 1

- Kalau butuh **satu kode untuk banyak exchange** → CCXT (library, bukan bot).
- Kalau butuh **bot lengkap + backtest** → Freqtrade (strategi indikator) atau Jesse (riset ketat).
- Kalau strateginya **market-making/arbitrase** → Hummingbot.
- Kalau mau **bot siap pakai ber-UI** → OctoBot, tetap mulai dari paper trading.
- Aturan yang berlaku untuk semuanya: **paper/testnet dulu, API key tanpa izin withdrawal, kill-switch, dan tidak ada live dengan uang asli tanpa persetujuan Melatix.**
