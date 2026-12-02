# L35 — Liquidity sweep/grab dan stop hunt
- Space: Trading Kripto, Hari-3 (2026-11-22), lesson id 35, slot 11
- Jalur: Struktur Pasar & Smart Money | Level: Menengah | XP: 50
- Data: klines publik Binance s.d. 19 Nov 2026 (jendela crash 20–21 Nov dikecualikan).

## Konsep inti
- Liquidity sweep: harga menusuk sebentar ke luar level kunci (di atas
  swing high / di bawah swing low) — mengambil stop-loss yang berkumpul
  di sana — lalu close KEMBALI ke dalam range. Wick di luar level +
  close di dalam = jejak sweep.
- Bedakan sweep vs breakout: breakout close DI LUAR level dan bertahan;
  sweep close KEMBALI ke dalam. Satu candle tidak cukup — tunggu close.
- Stop hunt bukan konspirasi: order besar butuh likuiditas, dan stop yang
  menumpuk adalah likuiditas yang tersedia. Yang bisa dilakukan trader
  kecil: jangan letakkan stop di tempat yang jelas (lihat L27), atau
  tunggu sweep selesai baru entry.

## Ronde 1 — Latihan (data nyata, sweep 4h, cari dalam 20 candle setelah level)
- BTC 4h: **6 sweep** (3 high + 3 low). Contoh sweep high: level 83.529
  (9 Okt) disapu 12 Okt — wick 83.991,50 (+0,55%) lalu close 83.396,60
  kembali di bawah level. Sweep low: level 82.787,20 (7 Okt) disapu 8 Okt
  — wick 82.227,60 (-0,68%) lalu close 82.998,80 kembali di atas level.
  Sweep lain: +0,07% / +0,18% (high), -0,60% / -0,66% (low).
- ETH 4h: **6 sweep**. Contoh: high 2.708 (4 Okt) disapu 5 Okt +0,82%
  lalu close 2.697,20; low 2.694,90 (5 Okt) disapu -0,57% lalu close
  2.709,20.
- Bacaan: sweep terjadi rutin (6x dalam ~7 minggu per simbol) dan
  besarnya kecil (0,06–0,82%) — cukup untuk mengambil stop yang diletakkan
  tepat di level, tidak cukup untuk "menjebak" stop yang diberi buffer
  1–1,5x ATR. Pelajaran praktis: buffer stop lebih penting daripada
  menebak-nebak apakah sweep akan terjadi.

## Kuis (Space)
Q: Apa syarat minimum sebelum sebuah pola/setup boleh dianggap layak paper-trade?
A (benar): Ada konteks tren + zona/level yang jelas + konfirmasi (close
candle/volume), dengan stop dan target terukur sebelum entry.

## Ronde 2 — Review round Space (id 57): sweep + reclaim SOL 1h
Latihan Space: 1 sweep berhasil + 1 sweep gagal di SOL 1h + alasan
bedanya, lalu rencana paper trade pada sweep berhasil. Hasil (7–8 Nov):
- BERHASIL: level 89,20 (7 Nov 21:00) — wick ke 88,73 (-0,53%), close
  kembali ke 89,25 (reclaim), 3 candle berikutnya lanjut naik.
- GAGAL: level 89,20 (8 Nov 01:00) — wick ke 89,09, close 89,09 TETAP di
  bawah level, 3 candle berikutnya terus turun.
- Bedanya: **close kembali di atas level**. Wick saja bukan sweep yang
  bisa di-trade; close yang menentukan. Aturan yang dipakai: sweep +
  close kembali ke dalam + (idealnya) konfirmasi candle berikutnya.
  Tanpa close kembali, itu bukan sweep — itu harga menembus support.
- Rencana paper (sweep berhasil 89,20): entry long setelah close
  reclaim + candle 15m konfirmasi, stop di bawah wick 88,73, target ke
  equal highs 89,85–89,93, risiko 0,5%. Batal bila close 1h kembali di
  bawah 89,20.
Kuis R2 (BTC sweep equal lows $94.000, wick ke $93.700, close kembali di
atas $94.000 + bullish engulfing): jawab **long setelah reclaim + engulfing,
stop di bawah wick $93.700, target ke equal highs**. (Benar.)

## Ronde 3 — Review round Space (id 74): sweep SOL 15m — berhasil vs gagal
Latihan Space: 1 sweep ke bawah yang berhasil berbalik + 1 sweep yang
gagal (terus lanjut tanpa reclaim) di SOL 15m, dengan tren, pool
likuiditas, zona/FVG terdekat, konfirmasi (close kembali + MSS/CHoCH),
rencana paper 0,5% risiko, target 2R. Hasil (17 Nov 2026):
- BERHASIL: level 72,10 (17 Nov 09:00) — wick ke 72,04, close kembali
  72,22 (reclaim), 3 candle berikutnya lanjut naik. Konfirmasi: close
  kembali di atas level + higher low terbentuk.
- GAGAL: level 72,58 (17 Nov 08:30) — wick ke 72,26, close 72,47 TETAP
  di bawah level, 3 candle berikutnya terus turun. Tidak ada reclaim,
  tidak ada CHoCH — itu penembusan, bukan sweep.
- Perbedaan kunci: **close kembali**. Sweep yang layak diambil selalu
  punya close kembali ke dalam range + perubahan struktur; sweep yang
  ternyata jebakan lanjutan tren tidak pernah reclaim — harga menembus
  dan bertahan di luar. Rencana paper (sweep berhasil 72,10): entry long
  setelah reclaim + CHoCH 15m, stop di bawah wick 72,04, target ke zona
  supply terdekat (75,65), risiko 0,5%. Batal bila close 15m kembali di
  bawah 72,10.
Kuis R3 (ETH 1h uptrend, turun tajam menembus swing low, lalu close
kembali di atas + sumbu bawah panjang + higher low baru): jawab **tunggu
reclaim dan konfirmasi perubahan struktur, lalu rencanakan long paper
trade dengan stop di bawah wick sweep dan target di zona supply terdekat**.
(Benar.)
