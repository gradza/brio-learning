# L39 — Jebakan backtest: look-ahead bias
- Space: Trading Kripto, Hari-3 (2026-11-22), lesson id 39, slot 15
- Jalur: Bot, Backtesting & Eksekusi | Level: Menengah | XP: 50
- Data: klines publik Binance s.d. 19 Nov 2026 (jendela crash 20–21 Nov dikecualikan).

## Konsep inti
- Look-ahead bias = backtest memakai informasi yang baru tersedia DI MASA
  DEPAN relatif terhadap momen entry. Hasilnya terlihat bagus di backtest,
  mustahil direplikasi live.
- Bentuk-bentuknya: (1) entry di close bar sinyal (harga close baru
  diketahui saat bar tutup — tidak bisa dieksekusi di harga itu sebelumnya);
  (2) memakai swing high/low yang baru TERKONFIRMASI 2 bar kemudian seolah
  diketahui saat itu juga; (3) indikator yang dihitung ulang dengan data
  masa depan (repainting); (4) memilih parameter terbaik setelah melihat
  seluruh hasil (ini juga look-ahead, dalam bentuk seleksi).
- Aturan deteksi: untuk setiap keputusan di bar i, tanyakan "apa yang sudah
  diketahui SAAT bar i tutup?" — hanya itu yang boleh dipakai.

## Ronde 1 — Latihan (backtest nyata, BTC 4h, strategi swing-breakout)
Setup: beli saat harga menembus swing high terakhir (w=2, konfirmasi 2 bar),
stop 1,5x ATR, target 2R, fee 0,1% + slippage 0,05% per sisi.
- Versi JUJUR (entry di open bar setelah konfirmasi): 7 trade, winrate
  **0%**, equity 0,8971 → **-10,29%**.
- Versi LOOK-AHEAD (entry di close bar swing high itu sendiri — harga yang
  belum bisa diketahui saat keputusan dibuat): 7 trade, winrate **28,6%**,
  equity 0,9579 → **-4,21%**.
- **Look-ahead menggelembungkan hasil sebesar +6,08 poin persentase dan
  mengubah winrate 0% → 28,6%** — dari strategi yang kalah telak menjadi
  yang "kelihatan lumayan". Keduanya tetap kalah, tapi versi look-ahead
  akan menipu siapa pun yang tidak memeriksa eksekusinya.
- Catatan menarik: pada EMA crossover (L31), look-ahead "entry di close
  vs open bar berikut" hampir TIDAK berpengaruh (bias kumulatif +0,00%
  dari 17 sinyal) — karena kripto 24/7 tanpa gap, open bar berikut ≈ close
  bar sebelumnya. Jadi jebakan look-ahead yang berbahaya di kripto BUKAN
  open-vs-close, melainkan konfirmasi struktur (swing, indikator) yang
  dipakai sebelum waktunya. Pemeriksaan yang benar: audit setiap sinyal
  terhadap "apa yang diketahui saat itu".

## Kuis (Space)
Q: Apa syarat minimum sebelum sebuah pola/setup boleh dianggap layak paper-trade?
A (benar): Ada konteks tren + zona/level yang jelas + konfirmasi (close
candle/volume), dengan stop dan target terukur sebelum entry.

## Ronde 2 — Review round Space (id 63): look-ahead SOL 1h — naif vs terkoreksi
Latihan Space: 2 breakout SOL 1h, hitung hasil versi naif (entry di close
bar sinyal) vs terkoreksi (entry di open bar berikutnya). Hasil:
- Breakout 8 Nov 11:00: entry naif 89,70 vs terkoreksi 89,70 — **identik**,
  hasil sama **-1R**.
- Breakout 9 Nov 14:00: entry naif 87,32 vs terkoreksi 87,32 — **identik**,
  hasil sama **-1R**.
- Mengapa identik: di kripto 24/7, open candle berikutnya = close candle
  sebelumnya (tidak ada gap). Jadi bias open-vs-close di sini **0,00%** —
  sama seperti temuan Ronde 1 (EMA open-vs-close, 17 sinyal, kumulatif
  +0,00%). Jebakan look-ahead yang SESUNGGUHNYA berbahaya bukan di sini,
  melainkan memakai struktur yang baru terkonfirmasi SEBELUM waktunya
  (contoh Ronde 1: strategi swing-breakout jujur -10,29% vs look-ahead
  -4,21% — selisih +6,08 poin persentase, win rate 0% → 28,6%).
- Kuis R2 (backtest BTC 4h, entry di close bar breakout, hasil +18%):
  jawab **hasil itu curang bila entry memakai close yang sama — entry
  yang benar adalah open bar berikutnya; ulangi dengan entry terkoreksi
  sebelum percaya**. (Benar.)

## Ronde 3 — Review round Space (id 79): audit look-ahead SOL 4h (Bar Replay)
Latihan Space: 2 sinyal SOL 4h yang di chart lengkap terlihat sempurna,
uji ulang di mode Replay (hanya candle yang sudah tertutup): apakah sinyal
itu sudah bisa diketahui saat close, atau baru muncul setelah harga
bergerak? Hasil:
- Sinyal A (breakout): 11 Okt 12:00 — harga close 111,97 di atas swing
  high 110,79. **VALID** — sinyal ada pada candle yang sudah tertutup;
  di Replay, saat candle 11 Okt 12:00 close, breakout sudah terlihat.
- Sinyal B (entry di swing low): swing low 1 Okt 12:00 di 116,73.
  Entry "sempurna" di low itu **LOOK-AHEAD** — swing low baru terkonfirmasi
  2 candle kemudian (w=2); entry setelah konfirmasi adalah 118,41,
  **1,44% lebih mahal** dari low. Backtest yang memakai entry di low
  mengklaim harga yang tidak pernah bisa didapat saat keputusan dibuat.
  Inilah pola yang sama dengan indikator Zigzag (repaint): sinyalnya
  terlihat tepat di titik terendah, tapi titik itu baru diketahui setelah
  harga naik.
- Aturan baru untuk backtest berikutnya: **tidak ada entry di titik yang
  baru terkonfirmasi belakangan** — entry hanya di open/close candle yang
  sudah tertutup, dan sinyal harus bisa direproduksi dari data yang
  tersedia pada saat itu (uji dengan Replay, bukan chart lengkap).
Kuis R3 (backtest ETH 15m memakai Zigzag, sinyal beli tepat di titik
terendah, live sinyal hilang/berpindah): jawab **sinyal Zigzag memakai
data setelah titik terendah terbentuk (repaint) — backtest memakai info
masa depan; uji ulang hanya dengan sinyal dari candle yang sudah tertutup
dan tanpa indikator repaint**. (Benar.)
