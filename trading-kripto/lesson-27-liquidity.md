# L27 — Liquidity: di mana stop-loss berkumpul
- Space: Trading Kripto, Hari-3 (2026-11-22), lesson id 27, slot 3
- Jalur: Struktur Pasar & Smart Money | Level: Menengah | XP: 50
- Data: klines publik Binance s.d. 19 Nov 2026 (jendela crash 20–21 Nov dikecualikan).

## Konsep inti
- Liquidity = kumpulan order yang menunggu dieksekusi. Stop-loss berkumpul di
  tempat yang "jelas": tepat di atas equal highs (stop para short / buy-stop
  breakout trader) dan tepat di bawah equal lows (stop para long).
- Equal highs/lows (dua swing high/low dalam toleransi ~0,3%) adalah peta
  stop-loss: harga cenderung "mengunjungi" level itu dulu sebelum bergerak
  ke arah sebenarnya — karena di sanalah likuiditasnya.
- Ini BUKAN teori konspirasi: ini mekanika order book. Trader besar butuh
  counterparty; stop-loss yang menumpuk adalah counterparty yang siap.
- Cara pakai: jangan pasang stop tepat di bawah low yang jelas (di sanalah
  stop hunt terjadi); beri buffer di luar cluster, atau tunggu sweep dulu
  baru entry (lihat L35).

## Ronde 1 — Latihan (data nyata, cluster swing ±0,3% di 4h)
- BTC 4h (300 candle, 1 Okt–19 Nov): **31 pasang equal highs** (stop buy
  berkumpul di atas) dan **35 pasang equal lows** (stop sell di bawah).
  Contoh: high 87.220 (2 Okt) ≈ 86.999 (5 Okt); high 85.037 (3 Okt) ≈
  84.898 (21 Okt); low 83.186 (1 Okt) ≈ 82.972 (13 Okt); low 84.972 ≈
  85.136 (5–6 Okt).
- ETH 4h: **19 pasang equal highs**, **25 pasang equal lows**. Contoh: high
  2.723,56 ≈ 2.725,13 (6 Okt); low 2.673,13 ≈ 2.679,63 (1–5 Okt);
  low 2.406,11 ≈ 2.409,09 (8–13 Okt).
- Bacaan: cluster ada di mana-mana — hampir setiap minggu ada beberapa pasang
  equal high/low. Artinya "liquidity ada di atas dan di bawah" hampir selalu
  benar, jadi klaim "harga pasti menyapu dulu" tidak falsifiable dan tidak
  bisa dipakai sebagai sinyal tunggal. Nilai praktisnya: tempatkan stop
  dengan sadar (jauh dari cluster yang jelas), bukan sebagai ramalan arah.

## Kuis (Space)
Q: Apa syarat minimum sebelum sebuah pola/setup boleh dianggap layak paper-trade?
A (benar): Ada konteks tren + zona/level yang jelas + konfirmasi (close
candle/volume), dengan stop dan target terukur sebelum entry.

## Ronde 2 — Review round Space (id 51): sweep SOL 1h + 1 breakout pembanding
Latihan Space: 2 sweep ke atas + 2 sweep ke bawah di SOL 1h + 1 sweep gagal
(yang ternyata breakout valid). Hasil deteksi (7–8 Nov 2026):
- Sweep up: level 89,85 (8 Nov 11:00, +0,02%) dan 89,93 (8 Nov 18:00, +0,09%).
- Sweep down: level 89,20 (7 Nov 21:00, -0,53%) dan 88,92 (8 Nov 16:00, -0,02%).
- Pembanding (bukan sweep): level 89,45 (8 Nov 11:00) — harga close DI ATAS
  level dan bertahan = breakout valid, bukan sweep.
- Aturan yang dipakai: sweep = wick keluar + close kembali ke dalam; breakout
  = close di luar + bertahan. Rencana paper untuk sweep down 89,20: entry
  long setelah close kembali di atas level + konfirmasi 15m, stop di bawah
  wick 88,73 + buffer, target ke liquidity berlawanan (equal highs ~89,90),
  risiko 0,5%. Sweep layak diambil hanya bila: (1) ada level likuiditas yang
  jelas, (2) close kembali ke dalam, (3) ada konfirmasi struktur. Dilewati
  bila harga close di luar dan bertahan (itu breakout, bukan sweep).
Kuis R2 (BTC equal highs $97.500, spike ke $98.200 lalu close kembali di
bawah + bearish engulfing; equal lows $94.000 di bawah): jawab **short
setelah konfirmasi bearish pasca-sweep, stop di atas wick $98.200, target
ke equal lows $94.000**. (Benar.)

## Ronde 3 — Review round Space (id 65): sweep SOL 15m + breakout pembanding
Latihan Space: 1 sweep di atas equal highs + 1 sweep di bawah equal lows
di SOL 15m (1H konteks), screenshot, jurnal, rencana paper 0,5% risiko.
Hasil (17 Nov 2026):
- Sweep up: level 71,71 (17 Nov 01:15, wick +0,26% di atas level, close
  kembali ke dalam). 3 candle berikutnya: **tidak berbalik** — harga
  tidak langsung turun; sweep saja tanpa follow-through.
- Sweep down: level 72,58 (17 Nov 06:00, wick -0,08%, close kembali ke
  dalam). 3 candle berikutnya: **tidak berbalik** juga.
- Kesimpulan 3 kalimat: (1) Sweep yang terdeteksi secara mekanis belum
  tentu diikuti reversal — keduanya di sini tidak berbalik dalam 45 menit.
  (2) Yang membedakan sweep yang layak diambil dari yang bukan adalah
  konfirmasi sesudahnya (close kembali + perubahan struktur + volume),
  bukan wick-nya. (3) Tanpa konfirmasi yang jelas, jawaban yang benar
  adalah **NO TRADE** — jangan dipaksakan entry.
- Rencana paper (bila sweep down 72,58 dikonfirmasi): entry long setelah
  close kembali di atas level + CHoCH 15m, stop di bawah wick, target
  2R ke equal highs terdekat, risiko 0,5%. Karena konfirmasi tidak muncul,
  rencana ini TIDAK dieksekusi.
Kuis R3 (BTC 1H equal highs $98.500, spike lalu close kembali di bawah +
pin bar bearish, volume tinggi): jawab **kemungkinan liquidity sweep/stop
hunt: tunggu konfirmasi close kembali di bawah level + struktur bearish
sebelum mempertimbangkan paper-short, jangan kejar breakout**. (Benar.)
