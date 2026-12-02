# L33 — Shooting star dan hanging man di puncak tren naik
- Space: Trading Kripto, Hari-3 (2026-11-22), lesson id 33, slot 9
- Jalur: Fondasi & Candlestick | Level: Menengah | XP: 50
- Data: klines publik Binance s.d. 19 Nov 2026 (jendela crash 20–21 Nov dikecualikan).

## Konsep inti
- Shooting star: body kecil di bawah, sumbu atas ≥ 2x body — pembeli sempat
  mendorong jauh ke atas lalu gagal, harga ditutup kembali ke bawah. Hanging
  man: bentuk sama (sumbu bawah panjang) tapi muncul di PUNCAK tren naik —
  penjual mulai berani masuk.
- Bentuk yang sama, makna yang berbeda menurut LOKASI: di dasar tren turun
  itu hammer (bullish), di puncak tren naik itu hanging man (bearish).
  Tanpa konteks tren, polanya tidak punya arti.
- Syarat layak paper-trade: tren naik jelas (di atas EMA50), di zona
  resistance, konfirmasi close berikut di bawah close pola, stop di atas
  high pola + target terukur.

## Ronde 1 — Latihan (data nyata, deteksi programatik)
Aturan deteksi: upper wick ≥ 2x body, body ≤ 45% range, close > EMA50 dan
di atas close 10 candle lalu (uptrend).
- BTC 1d (200 candle): **0 shooting star valid** di puncak uptrend.
  SOL 1d: **0**. Bukan bug detektor — pasar Okt–Nov 2026 memang didominasi
  tren turun (lihat bias D1 bearish di L30), jadi "puncak tren naik" hampir
  tidak ada. Pola yang tidak muncul = data, bukan kegagalan.
- ETH 1d: **1** — 2026-09-14, O 2.477,10 / H 2.615,00 / L 2.464,71 /
  C 2.515,75, upper wick 66% range. Konfirmasi: YA (close berikut di bawah).
  Hasil 3 candle: **0R** (tidak kena target 2R maupun stop).
- BTC 4h: **1** — 2026-10-19 04:00, O 82.530,81 / H 83.158,00 / C 82.716,68,
  upper wick 65,5%. Konfirmasi: YA. Hasil: **0R**.
- Bacaan: 2 pola valid, 0 yang membayar 2R dalam 3 candle. Shooting star
  menandai kelelahan pembeli — tapi kelelahan saja tidak sama dengan
  reversal. Butuh struktur (CHoCH/BoS ke bawah) sebagai konfirmasi kedua.

## Kuis (Space)
Q: Apa syarat minimum sebelum sebuah pola/setup boleh dianggap layak paper-trade?
A (benar): Ada konteks tren + zona/level yang jelas + konfirmasi (close
candle/volume), dengan stop dan target terukur sebelum entry.

## Ronde 2 — Review round Space (id 59): shooting star SOL 1h — valid vs tidak
Latihan Space: 2 shooting star valid + 2 tidak valid di SOL 1h, sertakan
alasan tiap pola. Hasil (SOL 1h, 10–19 Nov):
- VALID: 19 Nov 10:00 (uptrend di atas EMA50, dekat resistance, konfirmasi
  TIDAK ada — candle berikut tidak close di bawah) dan 19 Nov 18:00
  (uptrend, dekat resistance, konfirmasi ADA).
- TIDAK VALID: 10 Nov 21:00 (bukan uptrend — harga di bawah EMA50; ini
  inverted hammer di tren turun, bukan shooting star) dan 16 Nov 17:00
  (bukan uptrend, dekat resistance tapi tanpa tren naik).
- Pelajaran: nama pola ditentukan oleh KONTEKS, bukan bentuk. Bentuk yang
  sama di tren turun = inverted hammer; di puncak tren naik = shooting
  star. Dua pola "valid" di 19 Nov muncul di hari yang sama dengan
  hammer-hammer gagal Ronde 2 L25 — konteks hari itu (19 Nov, harga
  jatuh ke ~72) adalah tren turun intraday yang kuat; shooting star di
  puncak lokal tetap gagal memberi follow-through yang berarti. Valid
  menurut checklist ≠ menguntungkan.
Kuis R2 (BTC shooting star di resistance, konfirmasi bearish, volume naik):
jawab **short setelah konfirmasi, stop di atas wick, target ke support
terdekat**. (Benar.)

## Ronde 3 — Review round Space (id 75): shooting star + hanging man SOL 4h
Latihan Space: 1 shooting star valid + 1 hanging man valid di SOL/BNB 1h
+ 2 pola mirip yang DITOLAK. Dikerjakan di SOL 4h (tidak ada data BNB):
- VALID: shooting star 28 Okt 08:00 (uptrend di atas EMA50, dekat
  resistance, konfirmasi ADA — candle berikut close di bawah low pola).
  Rencana paper: short setelah konfirmasi, stop di atas high pola,
  target 1–2R, risiko 0,5%.
- DITOLAK: 14 Okt 16:00 (bukan uptrend, tidak dekat resistance, tanpa
  konfirmasi) dan 9 Nov 08:00 (bukan uptrend — ini inverted hammer di
  tren turun, bukan shooting star; bentuk sama, konteks beda).
- Hanging man kedua yang valid **tidak ditemukan** di window SOL 4h —
  contoh valid kedua diambil dari Ronde 2 (SOL 1h, 9 Nov 08:00, inverted
  hammer +2R dengan konfirmasi). Dilaporkan apa adanya, bukan dipaksakan.
- Kesimpulan: pola valid yang paling meyakinkan adalah 28 Okt — ia punya
  ketiganya (tren + lokasi + konfirmasi). Pola yang ditolak gagal di
  konteks, bukan di bentuk.
Kuis R3 (BTC 4h uptrend, resistance, candle body kecil di bawah + upper
shadow 3× body, candle berikut close merah di bawah low): jawab **itu
shooting star dengan reversal bearish terkonfirmasi: pertimbangkan short
paper-trade, stop di atas high shadow, batalkan bila harga close kembali
di atas high**. (Benar.)
