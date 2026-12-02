# Pelajaran 7 — Putaran 2: Perbandingan Mesin Backtest (Variasi dari Putaran 1)

Space: Trading Kripto · 2026-11-20 · Jalur: Bot, Backtesting & Eksekusi

Putaran 1 membandingkan 5 bot/library secara umum. Putaran 2 masuk lebih
dalam ke satu sudut yang berbeda: **mesin backtesting-nya** — karena
pelajaran dari Space ini tegas: tidak ada strategi Pine Script kanonik yang
terbukti menguntungkan setelah biaya (ketujuh strategi yang diuji di BTCUSDT
gagal out-of-sample). Jadi yang menentukan bukan botnya, melainkan cara
menguji strateginya.

## Tabel: backtesting di Freqtrade vs Jesse vs OctoBot

| Aspek | Freqtrade | Jesse | OctoBot |
|---|---|---|---|
| Bahasa strategi | Python + pandas | Python (framework Jesse) | Python, atau strategi bawaan via UI tanpa coding |
| Data historis | Unduh dari exchange via CLI (`download-data`); disimpan lokal | Impor candle dari exchange; backtest dikenal cepat | Unduh/backtest dari dalam WebUI |
| Cara backtest dijalankan | `freqtrade backtesting` — menguji strategi pada data yang diunduh, dengan fee & slippage yang bisa dikonfigurasi | Backtest di dalam framework; fokus pada kecepatan dan metrik yang rapi | Backtest strategi (termasuk strategi bawaan) sebelum paper/live |
| Optimasi parameter | Hyperopt (machine learning) untuk ROI, stop-loss, trailing stop | Optimasi parameter + mode riset; penekanan pada validasi | Optimasi terbatas; lebih menekankan kemudahan |
| Perlindungan dari overfitting | Harus disiplin sendiri: pisahkan in-sample vs out-of-sample, walk-forward manual | Framework mendorong pengujian ketat; tetap butuh disiplin yang sama | Paling berisiko lengah: strategi bawaan + UI mudah membuat pengguna percaya hasil backtest begitu saja |
| Paper trading setelah backtest | Dry-run (simulasi uang) — wajib menurut dokumentasi resmi sebelum live | Paper trading / live dengan risk management terstruktur | Mode paper trading bawaan |
| Cocok untuk | Strategi indikator yang butuh optimasi parameter sistematis | Riset strategi yang butuh bukti statistik sebelum live | Pemula yang mau mencoba strategi bawaan dengan cepat |

## Tiga jebakan backtest yang harus dihindari (dari materi Space)

1. **Overfitting (curve-fitting):** parameter yang "sempurna" di data lama
   hampir selalu gagal di data baru. Hyperopt Freqtrade adalah alat yang
   kuat — dan justru karena itu berbahaya kalau dipakai tanpa data
   out-of-sample.
2. **Look-ahead bias:** strategi yang memakai data yang "belum terjadi"
   pada saat sinyal muncul (mis. memakai close candle yang belum selesai).
   Backtest yang jujur hanya memakai data yang tersedia pada momen itu.
3. **Mengabaikan biaya:** fee + slippage + spread. Strategi yang untung
   0,1% per trade bisa berubah rugi setelah fee 0,1% per sisi. Freqtrade
   mengizinkan konfigurasi fee; kalau fee di-set 0, hasil backtest bohong.

## Uji endpoint putaran 2 (file: review2_endpoint.py, hasil: review2_hasil.txt)

Variasi dari putaran 1 (yang memakai `/ticker/price`): putaran 2 memakai
`/ticker/24hr` (statistik 24 jam) dan `/depth` (order book) untuk BTC/USDT
dan ETH/USDT — endpoint yang sama yang dipakai CCXT di balik
`fetchTicker` lengkap dan `fetchOrderBook`. Hasil ringkas: BTC −3,479%
dalam 24 jam (high 64.080 / low 61.230, volume ±23.355 BTC ≈ 1,45 miliar
USDT, 3,83 juta trade); ETH −3,165% (high 1.817,57 / low 1.717,82, volume
±358.636 ETH ≈ 631 juta USDT). Spread bid/ask 0,01 di kedua pair —
pasar sangat likuid. Angka bid/ask 5 level hanyalah snapshot sesaat,
bukan sinyal.

## Kesimpulan putaran 2

Backtest yang baik bukan soal bot mana yang dipakai, melainkan soal
kejujuran pengujiannya: data out-of-sample, tanpa look-ahead, dengan biaya
dihitung. Freqtrade dan Jesse memberi alat yang lebih tajam untuk itu;
OctoBot memberi kemudahan — dengan risiko pengguna jadi kurang kritis.
Apa pun alatnya, urutan yang benar tetap: backtest jujur → dry-run/paper →
baru pertimbangkan live (dan live tetap butuh persetujuan Melatix).
