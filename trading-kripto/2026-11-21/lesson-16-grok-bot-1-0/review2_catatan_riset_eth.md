# L16 Ronde 2 (REVIEW) — Catatan Riset Tim (FIKTIF) — ETH/USDT, 21 November 2026

**Skenario BERBEDA dari Ronde 1:** koin berbeda (ETH, bukan BTC) · **Tanggal:** Sabtu, 21 Nov 2026
**Sumber data:** Klines publik Binance, file lokal `data/ethusdt_1d.json` (120 candle,
25 Jul–21 Nov 2026). Angka dihitung dari file data (lihat `r2` di bawah — ringkasan
perhitungan: close, perubahan, volume, EMA 200 aproksimasi). **Bukan saran investasi.
Paper trading saja.**

## 1. Posisi harga saat ini
ETH menutup 21 Nov di **$1.609,07** — hanya **$27,60 di atas low 120 hari ($1.581,47)**,
yang disentuh sehari sebelumnya (20 Nov). Dalam 120 candle, harga bergerak dari high
**$2.807,34** ke low $1.581,47 (range 77,5%). Candle 20 Nov sendiri jatuh dari buka
$1.757,31 ke tutup $1.623,09 (body −$134,22 dalam sehari) — penurunan harian terbesar
dalam periode ini.

## 2. Kecepatan penurunan
Tujuh close harian terakhir: $1.835 → $1.821 → $1.825 → $1.777 → $1.757 → $1.623 →
$1.609. Perubahan harga: **−9,05% (7 hari), −28,17% (14 hari), −32,65% (30 hari)**.
Dua hari terakhir (−7,6% lalu −0,9%) menunjukkan penurunan melambat setelah jatuh besar,
tapi belum ada pembalikan.

## 3. Volume: tekanan jual masih ada
Volume rata-rata 7 hari **347.733 ETH/hari**, **+29,5%** di atas rata-rata 30 hari
(268.565 ETH/hari). Sama seperti BTC di Ronde 1: volume naik bersamaan dengan harga
turun — tekanan jual aktif, bukan penurunan sepi.

## 4. Posisi terhadap EMA 200 (dengan catatan)
Harga **−25,60% di bawah EMA 200** (≈ $2.162,72). **Catatan penting:** hanya 120 candle
D1 yang tersedia, jadi EMA 200 ini aproksimasi (seed dari close pertama), bukan EMA 200
penuh 200 periode — jangan pakai sebagai level presisi.

## 5. Yang belum terjawab / batas data
- Apakah low 20 Nov ($1.581,47) bertahan, atau ini baru awal leg turun berikutnya?
- Apakah jeda Glamsterdam (upgrade Ethereum, dijeda 6 Nov) berpengaruh ke sentimen?
  Data harga saja tidak bisa menjawab — perlu sumber primer (Ethereum Foundation / ACD).
- Tidak ada data order book, funding rate, atau arus ETF di file ini.
- Data berakhir 21 Nov 2026; semua kesimpulan kedaluwarsa begitu candle baru terbentuk.

## Kesimpulan tim (sementara)
Bias jangka pendek-menengah **bearish**: harga di bawah EMA 200 (aproksimasi), turun
tiga minggu berturut-turut, volume naik saat turun, dan harga menempel di low 120 hari.
**Tidak ada rekomendasi entry di dokumen ini.** Keputusan apa pun butuh invalidasi
tertulis (misalnya close harian kembali di atas $1.825) dan manajemen risiko.
