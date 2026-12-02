# L29 — Stop loss di level logis — tidak pernah digeser menjauhi posisi
- Space: Trading Kripto, Hari-3 (2026-11-22), lesson id 29, slot 5
- Jalur: Strategi In/Out & Risk Management | Level: Menengah | XP: 50
- Data: klines publik Binance s.d. 19 Nov 2026 (jendela crash 20–21 Nov dikecualikan).

## Konsep inti
- Stop loss diletakkan di level yang MEMBATALKAN ide trade: di bawah swing
  low terakhir (untuk long) atau di atas swing high terakhir (untuk short),
  dengan buffer kecil di luarnya. Bukan di angka bulat asal, bukan di
  "persentase yang enak" (mis. -2% karena enak dihitung).
- Aturan keras: stop TIDAK PERNAH digeser menjauhi posisi. Menggeser stop
  menjauh = mengubah risiko setelah entry = mengubah R:R yang sudah
  disetujui sebelum trade. Yang boleh: menggeser stop MENDEKATI harga
  (trailing / break-even) setelah harga bergerak sesuai rencana.
- Alternatif yang sah: stop 1,5–2x ATR(14) dari entry — memberi ruang pada
  noise normal pasar. Pilih salah satu (level logis ATAU ATR), jangan campur
  sembarangan.
- Ukuran posisi = (akun × %risiko) ÷ jarak stop. Risiko per trade 1%.

## Ronde 1 — Latihan (data nyata, setup 19 Nov 2026, akun $10.000, risiko 1%)
- ETH 1d: harga 1.757,32. Swing low terakhir 1.711,08 (15 Nov). Stop logis
  1.709,37 (di bawah low + buffer 0,1%). Jarak risiko 47,95 = **2,73%**.
  Qty = $100 ÷ 47,95 = **2,0855 ETH**. Setup VALID (jarak stop wajar).
- BTC 1d: harga 61.986,73. Swing low terakhir 62.006 (15 Nov) — praktis
  SAMA dengan harga saat ini. Stop logis 61.943,99, jarak hanya 42,74 =
  **0,07%**. Qty = $100 ÷ 42,74 = 2,34 BTC (leverage implisit tidak masuk
  akal). **Setup TIDAK VALID**: stop terlalu dekat, sekali noise langsung
  kena. Keputusan benar: TIDAK ADA TRADE.
- Alternatif BTC dengan stop 1,5x ATR: ATR14 = 2.632,84 → stop 58.037,46,
  jarak 3.949,27 (6,37%), qty 0,0253 BTC. Ini setup yang waras — tapi
  artinya harga harus turun ke 58.037 dulu sebelum ide dibatalkan; R:R
  harus dihitung ulang terhadap target (lihat L37).
- Pelajaran: stop yang "benar" kadang berarti tidak ada trade. Memaksakan
  entry dengan stop 0,07% sama saja dengan berjudi tanpa proteksi.

## Kuis (Space)
Q: Apa syarat minimum sebelum sebuah pola/setup boleh dianggap layak paper-trade?
A (benar): Ada konteks tren + zona/level yang jelas + konfirmasi (close
candle/volume), dengan stop dan target terukur sebelum entry.

## Ronde 2 — Review round Space (id 55): SL luar swing + godaan geser
Latihan Space: 3 swing di SOL 1h (2 long + 1 short), stop di luar swing +
0,5 ATR, ukuran posisi 0,5% risiko, plus tulis godaan untuk geser stop dan
hitung risikonya bila tetap dilakukan. Hasil (19 Nov 2026):
- Long 17:00: entry 73,83, stop 72,26 (risiko 1,57/unit), qty 31,91 SOL
  → **-1R** (stop tersentuh dalam 5 candle).
- Long 21:00: entry 72,24, stop 71,64 (risiko 0,60/unit), qty 83,23 SOL
  → **+2R**.
- Short 18:00: entry 74,08, stop 75,11 (risiko 1,03/unit), qty 48,61 SOL
  → **0R** (belum kena stop/target dalam 5 candle).
- Godaan: geser stop 1 ATR menjauh → risiko naik dari $50 menjadi
  $75,96 (+52%), $126,69 (+153%), $90,69 (+81%). **Sekali digeser, risiko
  menjadi tidak terbatas** — $50 menjadi $127 di setup kedua. Stop yang
  sudah ditentukan = janji pada diri sendiri; menggesernya = mengubah
  rencana karena takut rugi, dan itu yang mengubah kerugian terkendali
  menjadi kerugian besar. Yang membedakan: stop di level logis (di luar
  swing) + ukuran posisi dari risiko — bukan keberanian menahan loss.
Kuis R2 (ETH entry 1.800, stop logis 1.760, risiko 1%, harga turun ke 1.765
dan godaan "tunggu saja"): jawab **biarkan stop bekerja di 1.760 — stop
logis adalah keputusan, bukan prediksi**. (Benar.)

## Ronde 3 — Review round Space (id 71): disiplin stop loss SOL 1h
Latihan Space: 2 setup SOL 1h arah berlawanan (awal Nov), SL logis di balik
swing/S/R, risiko 0,5% ($50), komitmen tertulis "SL tidak akan digeser
menjauh", lalu bandingkan bila SL digeser 1×ATR. Hasil (7 Nov 2026):
- Long 15:00: entry 89,56, stop 88,97 (risiko 0,59/unit), qty 84,75 SOL
  → **-1R** (stop tersentuh dalam 5 candle).
- Short 14:00: entry 89,95, stop 90,33 (risiko 0,38/unit), qty 131,00 SOL
  → **0R** (belum kena stop/target dalam 5 candle).
- Pembanding (bila SL digeser 1×ATR menjauh dan tetap kena): long rugi
  **$88,98** (bukan $50, +78%); short rugi **$97,60** (+95%). Hampir dua
  kali lipat — dari satu keputusan "memberi ruang bernapas".
- Momen godaan: saat harga mendekati SL, otak menawarkan alasan ("sebentar
  lagi berbalik", "ini cuma wick"). Keputusan yang diambil: biarkan SL
  bekerja. SL adalah keputusan yang dibuat saat kepala dingin; mengubahnya
  saat kepala panas = membatalkan rencana dengan emosi.
Kuis R3 (ETH long $3.200, stop logis $3.080, harga turun ke $3.110, godaan
geser stop ke $2.980): jawab **salah — menggeser stop menjauh mengubah
risiko dari 1R menjadi 2R tanpa mengubah alasan invalidasi; stop hanya
boleh digeser mendekat (mis. ke breakeven), tidak pernah menjauh**. (Benar.)
