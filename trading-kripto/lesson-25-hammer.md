# L25 — Hammer dan inverted hammer di dasar tren turun
- Space: Trading Kripto, Hari-3 (2026-11-22), lesson id 25, slot 1
- Jalur: Fondasi & Candlestick | Level: Menengah | XP: 50
- Data: klines publik Binance s.d. 19 Nov 2026. Jendela crash 20–21 Nov 2026
  DIKECUALIKAN (anomali, keputusan Melatix 2026-11-21) — tidak dipakai di sini.

## Konsep inti
- Hammer: body kecil di sepertiga atas range, sumbu bawah ≥ 2x body, sumbu atas
  minimal. Inverted hammer: sumbu panjang di ATAS, body kecil di bawah.
- Artinya hanya satu: penjual sempat mendorong jauh ke bawah (hammer) atau pembeli
  sempat mendorong jauh ke atas lalu gagal (inverted hammer) — lalu harga
  ditutup kembali. Itu sinyal penolakan, BUKAN sinyal reversal.
- Syarat layak paper-trade: (1) konteks tren turun yang jelas, (2) di zona
  support/level terdekat, (3) konfirmasi: candle berikut close di atas close
  hammer (long), (4) stop di bawah low hammer + target terukur sebelum entry.
  Tanpa keempatnya, hammer hanyalah satu candle.

## Ronde 1 — Latihan (data nyata, deteksi programatik)
Aturan deteksi: lower wick ≥ 2x body, body ≤ 45% range, close < EMA50 dan
di bawah close 10 candle lalu (downtrend). Hasil:
- BTC 1d (200 candle, Mei–19 Nov 2026): hanya **1** hammer valid —
  2026-11-09, O 74.851 / L 73.750 / C 75.368, lower wick 59,6% range.
  Konfirmasi: TIDAK (close berikut di bawah close hammer). Hasil 3 candle:
  **-1R** (stop di bawah low kena).
- ETH 1d: hanya **1** hammer valid — 2026-10-24, O 2.387,61 / L 2.282,46 /
  C 2.358,82, lower wick 70,8%. Konfirmasi: TIDAK. Hasil: **0R**
  (tidak kena target maupun stop dalam 3 candle).
- BTC 4h: 3 hammer — 22 Okt 16:00 (0R), 25 Okt 08:00 (-1R, konfirmasi ada
  tapi stop tetap kena), 26 Okt 20:00 (-1R).
- **Total 5 hammer valid: 0 menang, 3 kalah (-1R), 2 netral.** Tanpa zona +
  konfirmasi yang ketat, hammer sebagai sinyal tunggal tidak menguntungkan
  di sampel ini. Itulah kenapa kuis menuntut konteks + zona + konfirmasi.

## Kuis (Space)
Q: Apa syarat minimum sebelum sebuah pola/setup boleh dianggap layak paper-trade?
A (benar): Ada konteks tren + zona/level yang jelas + konfirmasi (close
candle/volume), dengan stop dan target terukur sebelum entry.

## Ronde 2 — Review round Space (id 50): jebakan hammer di SOL 1h
Latihan Space: cari 2 hammer + 2 inverted hammer di SOLUSDT 1H, minimal
2 di antaranya contoh GAGAL/jebakan; risiko paper 0,5%/trade, stop di bawah
low pola, target 2R. Hasil deteksi programatik (SOL 1h, 7–19 Nov):
- Hammer 10 Nov 02:00 (downtrend, tanpa konfirmasi) → **-1R**.
- Hammer 10 Nov 06:00 (downtrend, tanpa konfirmasi) → **-1R**.
- Inverted hammer 10 Nov 21:00 (downtrend, tanpa konfirmasi) → **-1R**.
- Inverted hammer 16 Nov 17:00 (downtrend, konfirmasi ADA) → **-1R**.
**Keempat-empatnya gagal — bahkan yang terkonfirmasi.** Di tren turun yang
kuat, hammer/inverted hammer bukan sinyal beli; ia hanya jeda sebelum
lanjutan turun. Pola paling bisa dipercaya di sampel ini: tidak ada —
kesimpulan yang benar adalah TIDAK MENGAMBIL setup hammer sama sekali di
regime ini. Kesalahan yang dihindari: entry hanya karena "bentuknya bagus".
Kuis R2 (ETH 4h, inverted hammer di support, candle berikut close di bawah
low dengan volume tinggi): jawab **batalkan rencana long** — konfirmasi
gagal, penjual masih dominan. (Benar.)

## Ronde 3 — Review round Space (id 68): hammer SOL 4h + jebakan tanpa zona
Latihan Space: 2 hammer + 2 inverted hammer SOL 1h setelah penurunan jelas
dekat support + 1 "hammer palsu" di tengah tren turun tanpa zona. Dikerjakan
di SOL 4h (slice baru vs Ronde 2) + palsu di 1h:
- Hammer 17 Okt 20:00 (downtrend, dekat support, konfirmasi ADA) → **0R**
  (tidak kena stop, tidak kena target dalam 3 candle).
- Hammer 20 Okt 00:00 (downtrend, dekat support, tanpa konfirmasi) → **0R**.
- Inverted hammer 14 Okt 16:00 (downtrend, dekat support, konfirmasi ADA)
  → **-1R**.
- Inverted hammer 9 Nov 08:00 (downtrend, dekat support, konfirmasi ADA)
  → **+2R** — satu-satunya yang menang.
- Palsu: hammer 13 Okt 00:00 di tengah tren turun TANPA zona support →
  **0R**, dilewati karena tidak ada alasan harga harus berbalik di sana.
- Kesimpulan 3 kalimat: (1) Hammer yang bentuknya sempurna tetap harus
  ditolak bila tidak ada zona dan konfirmasi. (2) Di SOL 4h, 4 dari 5 pola
  tidak menghasilkan apa-apa — pola candle saja bukan edge. (3) Satu-satunya
  pemenang (+2R) punya ketiganya: tren turun yang jelas, zona support,
  dan konfirmasi — dan itu pun hanya 1 dari 4.
Kuis R3 (BTC 4h, long dari hammer, candle berikut close DI BAWAH low
hammer): jawab **setup batal/invalid karena low hammer ditembus; keluar
sesuai rencana stop loss, catat loss 1R, jangan paksa long baru tanpa setup
baru**. (Benar.)
