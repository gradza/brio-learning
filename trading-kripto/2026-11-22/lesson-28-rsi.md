# L28 — RSI(14): momentum, bukan sinyal jenuh mutlak
- Space: Trading Kripto, Hari-3 (2026-11-22), lesson id 28, slot 4
- Jalur: Indikator & Volume | Level: Menengah | XP: 50
- Data: klines publik Binance s.d. 19 Nov 2026 (jendela crash 20–21 Nov dikecualikan).

## Konsep inti
- RSI(14) mengukur kecepatan perubahan harga 14 periode terakhir, skala 0–100.
  >70 = momentum naik kuat, <30 = momentum turun kuat. Itu saja.
- Kesalahan klasik: membaca >70 sebagai "pasti turun" dan <30 sebagai "pasti
  naik". Dalam tren kuat, RSI bisa berhari-hari di >70 sementara harga terus
  naik — itulah yang disebut "RSI nempel di overbought".
- Penggunaan yang benar: (1) baca RSI sebagai momentum/regime, (2) divergensi
  (harga lower low, RSI higher low) sebagai peringatan melemahnya momentum —
  BUKAN sinyal entry, (3) selalu dengan konteks tren + zona.

## Ronde 1 — Latihan (data nyata, RSI(14) 1d)
- BTC 1d (200 candle): RSI>70 sebanyak **25x** — 5 candle kemudian harga
  malah LEBIH TINGGI 14x, turun >2% hanya 5x. RSI<30 sebanyak **29x** —
  lanjut turun 12x, naik >2% hanya 9x.
- ETH 1d: RSI>70 **24x** — lanjut naik 13x, turun >2% hanya 3x. RSI<30
  **49x** — lanjut turun 31x, naik >2% hanya 9x.
- **Kesimpulan keras: "overbought = jual" gagal lebih sering daripada berhasil.**
  Di BTC, setelah RSI>70 harga lebih sering naik lagi (14/25) daripada turun
  >2% (5/25). Di ETH, 13/24 lanjut naik vs 3/24 turun >2%.
- Divergensi bullish (harga lower low, RSI higher low): BTC 2x
  (8→15 Okt: low 80.393→79.800, RSI 37,1→40,9; 18→24 Okt: low 80.684→
  79.220, RSI 33,6→41,9). ETH 4x (termasuk 8→15 Okt: low 2.406→2.318,
  RSI 23,6→29,6). Divergensi = momentum melemah, bukan jaminan reversal —
  tetap butuh konfirmasi struktur (CHoCH/BoS) sebelum entry.
- RSI terakhir 19 Nov: BTC **11,2**, ETH **12,9** — momentum turun ekstrem,
  konsisten dengan bias D1 bearish di L30. Tetap dibaca sebagai momentum,
  bukan "waktunya beli": RSI<30 sebanyak 29x (BTC) dan 49x (ETH) dalam sampel,
  dan mayoritas lanjut turun.

## Kuis (Space)
Q: Apa syarat minimum sebelum sebuah pola/setup boleh dianggap layak paper-trade?
A (benar): Ada konteks tren + zona/level yang jelas + konfirmasi (close
candle/volume), dengan stop dan target terukur sebelum entry.

## Ronde 2 — Review round Space (id 54): RSI ekstrem SOL 1h — lawan vs ikut
Latihan Space: 2x RSI>70 + 2x RSI<30 di SOL 1h, durasi, divergensi, lalu
bandingkan skenario (a) melawan momentum saat RSI sentuh ekstrem vs
(b) mengikuti momentum setelah pullback/retest (risiko 0,5%, target 2R).
Hasil (SOL 1h, 7–19 Nov):
- RSI>70: 11 Nov 20:00 (RSI 72,8, durasi 1 candle) → harga -2,73% 10 candle
  kemudian; 17 Nov 05:00 (RSI 72,5, durasi 2 candle) → -0,28%.
- RSI<30: 8 Nov 21:00 (RSI 23,5, durasi 2 candle) → -0,47% 10 candle
  kemudian (lanjut turun!); 9 Nov 07:00 (RSI 29,0, durasi 1 candle) → +1,24%.
- Catatan penting: di SOL 1h, RSI ekstrem hanya bertahan **1–2 candle** —
  tidak ada "RSI nempel di >70 seminggu" seperti contoh kuis. Skenario (a)
  melawan momentum: 2 dari 4 contoh bergerak melawan (rugi); skenario (b)
  mengikuti momentum: tidak ada setup pullback bersih di 4 contoh ini —
  kesimpulannya: **di window ini, kedua skenario sama-sama tidak punya edge
  yang terukur; keputusan benar adalah tidak trade dari RSI saja.**
  RSI ekstrem = momentum berlanjut sampai ada bukti pelemahan (divergensi /
  gagal higher high / break struktur). RSI mulai melemah bila: divergensi
  muncul, harga gagal membuat higher high baru, atau struktur patah.
Kuis R2 (ETH uptrend kuat, RSI 72–78 seminggu, tanpa divergensi; pemula mau
short karena RSI>70): jawab **RSI>70 = momentum beli masih kuat, jangan
short hanya karena angka itu; tunggu konfirmasi pelemahan**. (Benar.)

## Ronde 3 — Review round Space (id 66): RSI SOL 4h — ekstrem yang bertahan
Latihan Space: 2x RSI>70 tapi harga terus naik + 2x RSI<30 tapi harga
terus turun di SOL 4h, lalu 1 rencana paper trade (entry setelah RSI
keluar dari zona jenuh + konfirmasi reversal, risiko 0,5%, target 2R).
Hasil jujur (SOL 4h):
- RSI>70: 5 Okt 04:00 (RSI 72,4, durasi 1 candle) → harga **-1,36%** 5
  candle kemudian; 12 Okt 00:00 (RSI 72,2, durasi 2 candle) → **-5,33%**.
  Kasus "RSI>70 tapi harga terus naik" **tidak ditemukan** di dua run
  pertama — keduanya justru terkoreksi.
- RSI<30: 7 Okt 12:00 (RSI 25,6, durasi **17 candle**!) → harga **-3,12%**
  5 candle kemudian (terus turun); 14 Okt 12:00 (RSI 27,2, durasi 1
  candle) → -1,64%.
- Temuan terpenting: RSI bisa bertahan di bawah 30 selama **17 candle
  4H (hampir 3 hari)** sementara harga terus turun — inilah bukti paling
  jelas bahwa "jenuh jual = pasti balik" adalah salah. RSI menunjukkan
  momentum berlanjut bila: harga terus membuat lower low baru dan RSI
  tetap di zona ekstrem. RSI mulai melemah bila: divergensi muncul,
  harga gagal membuat lower low baru, atau struktur patah.
- Rencana paper: entry short HANYA setelah RSI keluar dari <30 + candle
  reversal + struktur melemah; bila tidak ada konfirmasi, tidak ada trade.
Kuis R3 (BTC uptrend harian, RSI>75 lima hari, pemula mau short): jawab
**tunggu konfirmasi pelemahan momentum (RSI turun dari overbought +
divergensi bearish atau candle reversal + struktur melemah) sebelum
mempertimbangkan short**. (Benar.)
