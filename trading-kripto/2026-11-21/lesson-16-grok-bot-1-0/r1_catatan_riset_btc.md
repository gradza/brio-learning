# Catatan Riset Tim (FIKTIF) — BTC/USDT, 21 November 2026

**Tim:** Riset Internal (simulasi latihan, bukan tim nyata) · **Tanggal:** Sabtu, 21 Nov 2026
**Sumber data:** Klines publik Binance, file lokal `data/btcusdt_1d.json` (120 candle, 25 Jul–21 Nov 2026)
dan `data/btcusdt_1h.json` (200 candle, 12–21 Nov 2026). Semua angka dihitung dengan skrip
`r1_hitung_data.py`. **Bukan saran investasi. Paper trading saja.**

## 1. Posisi harga saat ini
BTC menutup 21 Nov di **$58.316,61** — close harian terendah dalam 30 hari terakhir dan hanya
**$538 di atas low 120 hari ($57.778,35)**. Dalam 120 candle, harga bergerak dari high
**$87.395,67** ke low $57.778,35 (range 51,3%). Di H1, 7 jam terakhir harga bergerak
sideways sempit di $58.309–$59.171 setelah penurunan tajam.

## 2. Kecepatan penurunan
Tujuh close harian terakhir turun berturut-turut: $65.351 → $64.883 → $64.947 → $63.068 →
$61.987 → $58.952 → $58.317. Perubahan harga: **−9,09% (7 hari), −23,13% (14 hari),
−28,37% (30 hari)**. Ini penurunan beruntun, bukan satu candle merah terisolasi.

## 3. Volume: tekanan jual masih ada
Volume rata-rata 7 hari **22.978 BTC/hari**, **+31,3%** di atas rata-rata 30 hari
(17.503 BTC/hari). Volume naik bersamaan dengan harga turun — konsisten dengan tekanan
jual yang masih aktif, bukan penurunan yang sepi (low-volume drift).

## 4. Posisi terhadap EMA 200 (dengan catatan)
Harga **−19,51% di bawah EMA 200** (≈ $72.455). **Catatan penting:** hanya 120 candle D1
yang tersedia, jadi EMA 200 ini aproksimasi (seed dari close pertama), bukan EMA 200
penuh 200 periode — jangan pakai sebagai level presisi. Arahnya jelas (di bawah rata-rata
panjang), angkanya tidak presisi.

## 5. Yang belum terjawab / batas data
- Apakah $57.778 (low 120 hari) bertahan sebagai support? Belum teruji ulang sejak disentuh.
- Apakah penurunan 7 hari berturut-turut ini capitulation atau masih awal leg turun? Data harga
  saja tidak bisa menjawab — perlu data on-chain dan sentimen.
- Tidak ada data order book, funding rate, atau arus ETF di file ini, jadi tidak ada kesimpulan
  tentang posisi leverage atau arus institusional.
- Data berakhir 21 Nov 2026; semua kesimpulan kedaluwarsa begitu candle baru terbentuk.

## Kesimpulan tim (sementara)
Bias jangka pendek-menengah **bearish**: harga di bawah EMA 200 (aproksimasi), turun 7 hari
berturut-turut, volume naik saat turun, dan harga menempel di low 120 hari. **Tidak ada
rekomendasi entry di dokumen ini.** Keputusan apa pun butuh invalidasi tertulis
(misalnya close harian kembali di atas $65.000) dan manajemen risiko — di luar cakupan
catatan ini.
