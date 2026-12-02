# L37 — Take profit bertingkat, partial exit, trailing stop setelah 2R, break-even
- Space: Trading Kripto, Hari-3 (2026-11-22), lesson id 37, slot 13
- Jalur: Strategi In/Out & Risk Management | Level: Menengah | XP: 50
- Data: klines publik Binance s.d. 19 Nov 2026 (jendela crash 20–21 Nov dikecualikan).

## Konsep inti
- Take profit bertingkat = keluar sebagian-sebagian, bukan semua di satu
  harga: 50% di 1R (kunci sebagian untung + kurangi risiko), 30% di 2R,
  20% dibiarkan jalan dengan trailing stop.
- Setelah 2R: trailing stop aktif (stop mengikuti harga pada jarak tertentu,
  mis. 1,5x ATR atau di bawah swing low terakhir). Setelah TP1 tercapai,
  stop sisa posisi dipindah ke break-even (entry) — trade tidak bisa lagi
  rugi (kecuali slippage/gap).
- Matematika ladder (contoh di bawah): bila semua target kena, hasil
  blended = 0,5×1R + 0,3×2R + 0,2×1,5R = **1,4R**. Lebih kecil dari 2R
  penuh — itu HARGA dari kepastian: partial exit mengorbankan upside
  demi mengurangi varians. Trader yang menuntut "2R penuh atau tidak sama
  sekali" mendapat varians yang lebih besar.

## Ronde 1 — Latihan (matematika nyata, setup L29, akun $10.000, risiko 1% = $100)
- ETH 1d: entry 1.757,32, stop 1.709,37, risiko 47,95/unit, qty 2,0855 ETH.
  TP1 (1R) = 1.805,27 → jual 50% = **+$50**. TP2 (2R) = 1.853,22 → jual
  30% = **+$60**. Sisa 20% trailing, asumsi kena di 1,5R = **+$30**.
  Total bila semua kena = **+$140 (1,4R)**. Bila harga berbalik setelah
  TP1 dan stop break-even kena: hasil = +$50 (dari partial) + $0 = +$50.
- BTC 1d (stop 1,5x ATR): entry 61.986,73, stop 58.037,46, risiko
  3.949,27/unit, qty 0,0253 BTC. TP1 = 65.936, TP2 = 69.885,27.
  Total bila semua kena = **+$140 (1,4R)** — sama, karena R dinormalisasi
  oleh ukuran posisi. Inilah gunanya berpikir dalam R, bukan dolar.
- Pelajaran: ladder yang "benar" bukan yang memaksimalkan R di atas kertas,
  tapi yang bisa dieksekusi konsisten. Rencana ini ditulis SEBELUM entry —
  mengubah TP di tengah jalan = trading tanpa rencana.

## Kuis (Space)
Q: Apa syarat minimum sebelum sebuah pola/setup boleh dianggap layak paper-trade?
A (benar): Ada konteks tren + zona/level yang jelas + konfirmasi (close
candle/volume), dengan stop dan target terukur sebelum entry.

## Ronde 2 — Review round Space (id 64): ladder SOL 4h — dua contoh berlawanan
Latihan Space: 2 contoh SOL 4h — satu tren lanjut jauh melewati 2R, satu
berbalik tajam setelah 2R — hitung hasil 3 skenario (keluar semua di TP2,
ladder, tahan sampai trailing).
- Hasil scan jujur: **tidak satu pun breakout swing-high SOL 4h di jendela
  ini mencapai TP2** (stop 1,5×ATR, target 2R). Dua breakout pertama yang
  ditemukan (11 Okt 12:00 dan 12 Okt 04:00) sama-sama **-1R** — tidak pernah
  sampai TP1. Jadi contoh "berbalik setelah 2R" tidak ada di data SOL 4h
  ini; yang ada adalah contoh "tidak pernah sampai TP1".
- Contoh tren lanjut (dari swing low, bukan breakout): swing low 2 Nov
  16:00 di 90,87 → puncak 98,14 = **+3,7R** (satuan 1,5×ATR). Entry 91,50,
  stop 89,90 (risiko 1,60), TP1 93,10, TP2 94,70:
  - Keluar semua di TP2: **+2,0R**.
  - Ladder (50% @1R, 30% @2R, 20% runner keluar 3R): **+1,7R**.
  - Tahan sampai trailing (keluar 3R): **+3,0R**.
- Contoh berbalik (kasus kuis, ETH 3.000 → 3.200 → 3.100): ladder 1,3R,
  keluar semua di TP2 2,0R, tahan (trailing di 3.100) 1,0R.
- Kesimpulan: ladder bukan pemaksimal return — ia **pengurang varians**.
  Saat tren lanjut, tahan menang (3,0R); saat berbalik, ladder menang
  atas tahan (1,3R vs 1,0R) tapi kalah dari keluar semua (2,0R). Dan di
  jendela SOL 4h ini, skenario yang paling sering terjadi adalah -1R —
  ladder tidak menyelamatkan entry yang buruk. **Catatan asumsi:** kuis
  R2 menghitung 1,3R karena runner keluar di 1R (3.100); file Ronde 1
  menghitung 1,4R karena runner keluar di 1,5R — keduanya benar di bawah
  asumsinya masing-masing; yang penting konsisten dalam satu rencana.
Kuis R2 (ETH 3.000, TP1 3.100, TP2 3.200, harga naik ke 3.200 lalu turun
ke 3.100): jawab **1,3R — 50% keluar di TP1 (0,5R) + 30% di TP2 (0,6R) +
20% runner keluar di 3.100 (0,2R)**. (Benar.)

## Ronde 3 — Review round Space (id 80): ladder SOL 1h — dua skenario
Latihan Space: 2 pergerakan SOL 1h ≥2R dari entry hipotetis, rencana
tertulis (entry, SL, ukuran posisi $10.000/0,5%), exit bertingkat (TP1 1R
jual 50% + SL ke BE, TP2 2R jual 30%, 20% trailing aktif setelah 2R),
simulasi skenario A (capai TP2 lalu trailing kena) vs B (hanya TP1 lalu
kembali ke BE), bandingkan dengan tanpa partial exit. Hasil:
- Contoh 1 (11 Nov 10:00): entry 83,88, TP1 85,02, TP2 86,16 — skenario
  **B** (hanya TP1 lalu kembali ke BE): ladder **+0,5R**, tanpa partial
  **0R**.
- Contoh 2 (11 Nov 13:00): entry 84,58, TP1 85,74, TP2 86,91 — skenario
  **B** juga: ladder **+0,5R**, tanpa partial **0R**.
- Skenario A (mencapai TP2) **tidak terjadi** pada dua contoh ini — kedua
  gerakan hanya sampai TP1 lalu berbalik. Kasus A diambil dari Ronde 2
  (swing low 2 Nov, MFE 3,7R): ladder 1,7R vs keluar semua 2,0R vs tahan
  3,0R.
- Kesimpulan: setup yang paling diuntungkan trailing stop adalah yang
  trennya lanjut jauh (kasus A); break-even justru membuat keluar terlalu
  cepat bila harga hanya "mampir" di BE lalu lanjut naik — tapi di dua
  contoh hari ini, BE menyelamatkan modal (0R vs -1R bila tidak ada BE).
  Ladder + BE = asuransi, bukan mesin profit: ia mengubah -1R menjadi
  0R dan 0R menjadi +0,5R, dengan harga mengorbankan upside saat tren
  lanjut.
Kuis R3 (ETH long $3.000, SL $2.900, TP1 1R jual 40% + SL ke BE $3.000,
TP2 2R jual 40%, 20% trailing aktif setelah 2R; harga naik ke $3.100 lalu
$3.180 lalu berbalik ke $3.000): jawab **+0,4R — 40% terjual di +1R
(0,4R) dan 60% sisanya keluar di break-even (0R); aturan break-even
berhasil melindungi modal**. (Benar.)
