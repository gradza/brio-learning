# L30 — Memetakan zona di MTF (H1/M15)
- Space: Trading Kripto, Hari-3 (2026-11-22), lesson id 30, slot 6
- Jalur: Multi-Timeframe & Sistem Trading | Level: Menengah | XP: 50
- Data: klines publik Binance s.d. 19 Nov 2026 (jendela crash 20–21 Nov dikecualikan).

## Konsep inti
- Alur MTF: HTF menentukan bias (D1/H4) → MTF menentukan zona (H1/M15) →
  LTF menentukan timing (M15/M5). Jangan pernah entry hanya dari satu TF.
- Aturan: trade SEARAH bias HTF; zona MTF adalah tempat menunggu (bukan
  tempat mengejar harga); timing LTF hanya mengeksekusi apa yang sudah
  diputuskan di TF besar.
- Zona = area (bukan garis): dari 3 swing high/low terakhir di TF tersebut.

## Ronde 1 — Latihan (data nyata, peta 19 Nov 2026)
- BTC: bias D1 **BEARISH** (close 61.987 vs EMA50 75.179 / EMA200 75.296 —
  harga jauh di bawah keduanya). Zona H1: resistance 64.952 / 63.300 /
  64.080; support 62.388 / 62.227 / 61.428. Zona M15: resistance 63.408 /
  63.302 / 62.344; support 62.662 / 61.760 / 61.428.
- ETH: bias D1 **BEARISH** (close 1.757 vs EMA50 2.207 / EMA200 2.235).
  Zona H1: resistance 1.813 / 1.817 / 1.791; support 1.793 / 1.750 /
  1.736. Zona M15: resistance 1.788 / 1.791 / 1.766; support 1.771 /
  1.752 / 1.736.
- Rencana yang konsisten dengan peta: TIDAK long melawan bias bearish D1.
  Skenario yang diizinkan sistem: tunggu harga naik ke zona resistance H1
  (BTC 63.300–64.950) lalu cari konfirmasi bearish di M15 (CHoCH +
  reversal) untuk short searah bias; atau tidak trade sama sekali.
  Long di support 61.428 tanpa konfirmasi = melawan bias = dilarang sistem.
- Catatan jujur: peta ini dibuat 19 Nov, tepat sebelum jendela crash
  20–21 Nov. Bias bearish D1 terbukti benar arahnya — tapi itu BUKAN bukti
  sistem ini "memprediksi crash". Sistem hanya melarang long melawan tren.

## Kuis (Space)
Q: Apa syarat minimum sebelum sebuah pola/setup boleh dianggap layak paper-trade?
A (benar): Ada konteks tren + zona/level yang jelas + konfirmasi (close
candle/volume), dengan stop dan target terukur sebelum entry.

## Ronde 2 — Review round Space (id 49): zona H1 + konfirmasi M5
Latihan Space: tandai demand/supply SOL H1, lalu cari konfirmasi di M5
(rejection / breakout + retest). Hasil (SOL, 18–19 Nov):
- Demand H1: 72,67 dan **72,10**; Supply H1: 75,65 dan 74,69.
- M5 dekat demand 72,10: **13 rejection** (wick menyentuh zona lalu close
  naik) dan **0 close di bawah zona** — zona bertahan sepanjang window M5
  yang disampel. Konfirmasi terkuat: rejection berulang di M5 + volume di
  atas rata-rata (lihat juga R2-L38: CHoCH valid 19 Nov 00:30, volume
  15.956 vs rata-rata 7.422).
- Catatan konfirmasi vs penolakan: zona DITOLAK bila ada close M5 di bawah
  demand dengan body penuh + retest gagal naik kembali. Di sini tidak ada
  satu pun close di bawah — zona valid sampai ada bukti sebaliknya.
Kuis R2 (BTC demand H1 di 61.000–62.000, M5: wick menyentuh 61.200 lalu
rejection + engulfing bullish): jawab **zona valid — entry setelah
konfirmasi M5 (rejection + engulfing), stop di bawah 61.000**. (Benar.)

## Ronde 3 — Review round Space (id 69): zona H4 + M15, 4 contoh SOL
Latihan Space: bias + zona H4 SOL, turun ke M15, 4 contoh (risiko 0,5%,
target 2R), kesimpulan kapan zona H4 harus diabaikan. Hasil:
- Demand 71,07: M15 **7 rejection, 0 close menembus** — zona kuat, valid.
- Demand 72,22: M15 22 rejection TAPI **18 close menembus** — zona sudah
  ditembus berulang kali → **abaikan zona ini** (inilah contoh yang diminta
  latihan: zona H4 yang tidak lagi dihormati di M15).
- Supply 75,78: 4 rejection, 0 close menembus — valid.
- Supply 75,65: 7 rejection, 0 close menembus — valid.
- Kesimpulan: zona H4 harus diabaikan bila M15 berulang kali close
  menembus zona itu (18× di 72,22) — penolakan wick saja tidak cukup bila
  close-nya sudah lewat. Kesalahan yang diperbaiki: dulu saya menghitung
  "sentuhan" tanpa membedakan wick vs close; sekarang close yang
  menentukan valid tidaknya zona.
Kuis R3 (SOL H1 uptrend, harga mendekati demand H1, M15 masuk zona tapi
belum ada penolakan/perubahan struktur): jawab **tunggu harga masuk zona
demand H1, lalu entry long hanya setelah konfirmasi M15 (penolakan/break
struktur kecil), stop di bawah zona sebagai invalidasi**. (Benar.)
