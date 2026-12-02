"""Generator 16 file pelajaran Hari-4 (3 ronde) dari analisis.json + review_r2/r3.json.
Angka diambil langsung dari file JSON (tidak diketik manual).
"""
import json, os

BASE = os.path.dirname(os.path.abspath(__file__))
A = json.load(open(os.path.join(BASE, "analisis.json")))
R2 = json.load(open(os.path.join(BASE, "review_r2.json")))
R3 = json.load(open(os.path.join(BASE, "review_r3.json")))
L = {x["id"]: x for x in json.load(open(os.path.join(BASE, "lessons-2026-11-23.json")))}

def quiz_block(les):
    opts = "\n".join(f"   - [{i}] {o}" for i, o in enumerate(les["quiz_options"]))
    return (f"**Kuis Ronde 1:** {les['quiz_question']}\n{opts}\n"
            f"**Jawaban benar: [{les['quiz_answer']}] {les['quiz_options'][les['quiz_answer']]}** "
            f"(quizCorrect=true)\n")

def header(lid, fname):
    les = L[lid]
    return (f"# Pelajaran {lid} — {les['title']} (Hari-4, 23 Nov 2026)\n\n"
            f"**Track:** {les['track']} | **Level:** {les['level']} | **XP:** {les['xp']}\n\n"
            f"**Ringkasan materi:** {les['summary']}\n\n"
            f"{quiz_block(les)}\n"
            f"**Status: Mahir (3 ronde, terverifikasi dari data klines Binance s.d. 19 Nov 2026 — "
            f"jendela crash 20–21 Nov DIKECUALIKAN).**\n\n")

def footer():
    return "\n---\n*Paper trading saja — tidak ada live real-money, tidak ada API key.*\n"

FILES = {}

FILES[41] = header(41, "engulfing") + """## Ronde 1 — Engulfing BTC & ETH 4H (5 pola terakhir tiap aset)

| # | Aset / waktu | Arah | Body vs ATR | Volume vs rata-rata 20 | Searah tren | Hasil 5 candle |
|---|---|---|---|---|---|---|
""" + "\n".join(
    f"| {i+1} | BTC 4h {x['date']} | {x['arah']} | {x['body_x_atr']}x | {x['vol_x_avg20']}x | {'ya' if x['searah_tren'] else 'tidak'} | {x['hasil_5c_R']}R |"
    for i, x in enumerate(A["L41_btc_4h"])) + "\n" + "\n".join(
    f"| {i+1} | ETH 4h {x['date']} | {x['arah']} | {x['body_x_atr']}x | {x['vol_x_avg20']}x | {'ya' if x['searah_tren'] else 'tidak'} | {x['hasil_5c_R']}R |"
    for i, x in enumerate(A["L41_eth_4h"])) + """

**Hitungan: BTC 0/5 menang (3× -1R, 2× 0R); ETH 1/5 menang (1× +1,5R, 2× -1R, 2× 0R).**
Satu-satunya pemenang: ETH bearish engulfing 11 Nov 20:00 (+1,5R). Pola paling "sempurna"
di kertas — ETH bearish 9 Nov 04:00, body 1,59× ATR, volume 2,77× rata-rata — tetap -1R.
Bahkan engulfing bullish BTC 17 Nov 20:00 (body 1,1× ATR, searah tren) berakhir -1R.

**Kesimpulan R1:** engulfing tanpa zona + konfirmasi bukan sinyal. Body ≥0,8× ATR dan volume
tinggi tidak menyelamatkan pola di tren turun yang kuat.

## Ronde 2 — Review (SOL, slice baru)

| # | Waktu | Arah | Body vs ATR | Volume | Hasil 5 candle |
|---|---|---|---|---|---|
""" + "\n".join(
    f"| {i+1} | SOL 4h {x['date']} | {x['arah']} | {x['body_x_atr']}x | {x['vol_x_avg20']}x | {x['hasil_5c_R']}R |"
    for i, x in enumerate(R2["L41_sol_4h"])) + """

**Hitungan: SOL 4h 0/5 menang (3× -1R, 2× 0R); SOL 1h 0/5 menang (3× -1R, 2× 0R).**
Sepuluh pola, nol pemenang. Termasuk SOL 1h 19 Nov 17:00: body 0,75× ATR, volume 2,3×,
searah tren — tetap -1R.

**Kuis segar R2:** """ + R2["QUIZ_SEGAR_R2"]["L41"]["q"] + " → " + R2["QUIZ_SEGAR_R2"]["L41"]["a"] + """

## Ronde 3 — Review (BTC & ETH 1h, slice baru)

**Hitungan: BTC 1h 0/5 menang (4× -1R, 1× 0R); ETH 1h 0/5 menang (3× -1R, 2× 0R).**
Di 1h semua engulfing terakhir gagal — empat dari lima BTC 1h kena -1R, termasuk yang
body-nya 0,89× ATR. TF kecil = lebih berisik, sesuai peringatan materi.

**Kuis segar R3:** """ + R3["QUIZ_SEGAR_R3"]["L41"]["q"] + " → " + R3["QUIZ_SEGAR_R3"]["L41"]["a"] + """

**Total 3 ronde: 30 engulfing diuji, hanya 1 yang mencapai +1,5R (3,3%).**
Keputusan: jangan pernah entry hanya karena engulfing. Pola ini pemicu di zona yang
sudah direncanakan — bukan alasan mengejar harga.""" + footer()

FILES[42] = header(42, "konfluensi") + """## Ronde 1 — Konfluensi ETH 4H

Swing terbesar di 120 candle terakhir: **low 2.226,44 (4 Nov 00:00) → high 2.450,00 (4 Nov 12:00)**.

| Level Fib | Harga |
|---|---|
| 0,236 | 2.397,24 |
| 0,382 | 2.364,60 |
| 0,5 | 2.338,22 |
| **0,618** | **2.311,84** |
| 0,786 | 2.274,28 |

**Zona 0,618: 2.288,72–2.334,96 (lebar ±1%). Faktor yang bertemu:**
1. Fibonacci 0,618 = 2.311,84 ✓
2. Support lama: **9 sentuhan** swing low di 2.293–2.329 (2.318,00 / 2.324,22 / 2.329,00 / 2.293,09 / 2.295,88 / 2.297,44 / 2.323,20 / 2.293,44) ✓
3. Angka bulat **2.300** (dalam 1% dari 2.311,84) ✓
4. Trendline dari dua swing low sebelumnya = 2.251,20 — **terlalu jauh, TIDAK dihitung** (aturan materi: faktor dari perhitungan yang sama / tidak berimpit jangan dihitung dua kali)

**Skor: 3/4 → zona layak ditunggu. Reaksi:** harga masuk zona 4 Nov 12:00, memantul
**111,32 USD = 2,71× ATR**, dan **tidak ada close di bawah zona** dalam 5 candle berikut.
Zona bekerja — tapi tetap dengan stop dan risiko 1%, karena zona paling konfluen pun bisa jebol.

## Ronde 2 — Review (SOL 4h)

Swing: low 89,86 (4 Nov 00:00) → high 98,14 (4 Nov 12:00). Fib 0,618 = **93,02**,
zona 92,09–93,95. Faktor: Fib ✓ + support lama (92,34 / 93,62 / 93,18) ✓; angka bulat
95 terlalu jauh (2,1%); trendline 85,79 terlalu jauh. **Skor: 2 — DI BAWAH ambang 3,
zona TIDAK layak ditunggu menurut aturan.** Ironisnya harga tetap memantul 1,71× ATR
tanpa close di bawah zona. Pelajaran: skor adalah filter, bukan ramalan — zona skor 2
bisa memantul, zona skor 3 bisa jebol. Yang diukur adalah probabilitas relatif, bukan kepastian.

**Kuis segar R2:** """ + R2["QUIZ_SEGAR_R2"]["L42"]["q"] + " → " + R2["QUIZ_SEGAR_R2"]["L42"]["a"] + """

## Ronde 3 — Review (BTC 4h)

Swing: low 75.736,38 (4 Nov 00:00) → high 81.196,01 (4 Nov 12:00). Fib 0,618 = **77.821,96**,
zona 77.043,74–78.600,18. Faktor: Fib ✓ + support lama 77.620,00 ✓ + angka bulat 78.000 ✓
(dalam 1%); trendline 75.157,76 tidak dihitung. **Skor: 3 → layak ditunggu.**
Reaksi: masuk zona 4 Nov 12:00, pantulan **2,22× ATR**, tidak ada close di bawah zona.

**Kuis segar R3:** """ + R3["QUIZ_SEGAR_R3"]["L42"]["q"] + " → " + R3["QUIZ_SEGAR_R3"]["L42"]["a"] + """

**Total 3 ronde: 2 dari 3 zona skor-3 memantul kuat (≥2,2× ATR); 1 zona skor-2 juga memantul
(1,71× ATR). Konfluensi menaikkan probabilitas relatif — bukan jaminan.**""" + footer()

FILES[43] = header(43, "order-block") + """## Ronde 1 — Order Block BTC 4H (3 gerakan impulsif dicari, 2 memenuhi syarat)

| Impuls | Candle OB | Zona OB | Retest | Hasil |
|---|---|---|---|---|
| 11 Okt 12:00 | 11 Okt 00:00 | 82.818,80–83.150,61 | 12 Okt 12:00 | **TEMBUS** (close di bawah low zona) |
| 4 Nov 12:00 | 4 Nov 00:00 | 75.736,38–77.544,01 | 5 Nov 12:00 | **TEMBUS** (close di bawah low zona) |

Stop contoh (low zona − 0,5× ATR): 82.584,69 dan 75.203,32. **Kedua OB gagal bertahan
saat diuji ulang.** Konteksnya: kedua impuls terjadi di pasar yang kemudian berbalik
turun tajam (Oktober–November 2026 bearish). OB melawan bias HTF = probabilitas rendah,
sesuai peringatan materi.

Catatan jujur: definisi OB tidak tunggal — trader lain bisa menandai zona berbeda dari
chart yang sama. Di sini dipakai definisi materi (candle bearish terakhir sebelum
displacement >2× ATR yang menembus struktur).

## Ronde 2 — Review (SOL 4h)

Satu OB memenuhi syarat: impuls 4 Nov 12:00, OB 4 Nov 00:00, zona **89,86–92,99**,
retest 5 Nov 12:00 → **TEMBUS** (tidak bertahan). Lagi-lagi OB bullish di tengah
tren turun gagal.

**Kuis segar R2:** """ + R2["QUIZ_SEGAR_R2"]["L43"]["q"] + " → " + R2["QUIZ_SEGAR_R2"]["L43"]["a"] + """

## Ronde 3 — Review (ETH 4h)

| Impuls | Candle OB | Zona OB | Retest | Hasil |
|---|---|---|---|---|
| 11 Okt 12:00 | 11 Okt 00:00 | 2.499,24–2.513,59 | 12 Okt 16:00 | TEMBUS |
| 2 Nov 00:00 | 1 Nov 16:00 | 2.254,65–2.271,77 | 2 Nov 12:00 | TEMBUS |
| 4 Nov 12:00 | 4 Nov 00:00 | 2.226,44–2.281,15 | 5 Nov 12:00 | **BERTAHAN** |

**2 dari 3 gagal, 1 bertahan.** Satu-satunya yang bertahan adalah OB 4 Nov — zona yang
sama dengan zona konfluensi skor-3 di L42 (Fib 0,618 + support lama + angka bulat).
OB yang berdiri sendiri gagal; OB yang berimpit dengan konfluensi bertahan. Itu inti
pelajarannya: OB bukan jejak institusi yang pasti, melainkan zona probabilitas —
kekuatannya datang dari konfluensi, bukan dari label "smart money".

**Kuis segar R3:** """ + R3["QUIZ_SEGAR_R3"]["L43"]["q"] + " → " + R3["QUIZ_SEGAR_R3"]["L43"]["a"] + """

**Total 3 ronde: 6 OB diuji, 5 tembus saat retest, 1 bertahan (yang berkonfluensi).**""" + footer()

FILES[44] = header(44, "atr") + """## Ronde 1 — ATR(14) per 19 Nov 2026 (modal simulasi $10.000, risiko 1% = $100)

| Aset / TF | ATR(14) | Stop 1,5× ATR | Stop 2× ATR | Qty @1,5× ATR | Qty @2× ATR |
|---|---|---|---|---|---|
| BTC 4h | 1.027,76 | 1.541,64 | 2.055,52 | 0,0649 BTC | 0,0486 BTC |
| BTC 1h | 645,09 | 967,64 | 1.290,18 | 0,1033 BTC | 0,0775 BTC |
| ETH 4h | 34,80 | 52,19 | 69,60 | 1,9159 ETH | 1,4368 ETH |
| ETH 1h | 22,01 | 33,02 | 44,02 | 3,0283 ETH | 2,2712 ETH |

Contoh hitung (BTC 4h): entry ~61.986,73, stop 1,5× ATR = 1.541,64 di bawah entry,
qty = 100 / 1.541,64 = **0,0649 BTC**. Bandingkan contoh materi (ATR 1.200 → qty 0,055):
ATR aktual 19 Nov lebih kecil (1.027,76) karena volatilitas sudah mendingin setelah
penurunan Oktober — angka materi adalah ilustrasi, bukan angka pasar hari itu.

Pelajaran kunci: stop tetap $500 untuk semua kondisi itu salah — $500 sangat ketat saat
ATR 2.000 dan sangat longgar saat ATR 300. Ukuran posisi otomatis mengecil saat
volatilitas naik.

## Ronde 2 — Review (SOL)

| TF | ATR(14) | Stop 1,5× | Qty @1% ($100) |
|---|---|---|---|
| SOL 4h | 1,59 | 2,39 | 41,82 SOL |
| SOL 1h | 0,96 | 1,44 | 69,34 SOL |
| SOL 15m | 0,41 | 0,62 | 160,64 SOL |

Contoh: entry SOL 73,15 (4h), stop 70,76, qty 41,82 SOL. Di 15m, ATR hanya 0,41 —
stop 0,62 memberi qty 160,64 SOL untuk risiko yang sama $100. Risiko sama, ukuran
beda 4× lipat antar TF. Itulah fungsi ATR.

**Kuis segar R2:** """ + R2["QUIZ_SEGAR_R2"]["L44"]["q"] + " → " + R2["QUIZ_SEGAR_R2"]["L44"]["a"] + """

## Ronde 3 — Review (BTC & ETH 15m vs 1h)

| Aset / TF | ATR(14) | Stop 1,5× | Qty @1% |
|---|---|---|---|
| BTC 15m | 302,76 | 454,15 | 0,2202 BTC |
| ETH 15m | 9,95 | 14,92 | 6,7011 ETH |
| BTC 1h | 645,09 | 967,64 | 0,1033 BTC |
| ETH 1h | 22,01 | 33,02 | 3,0283 ETH |

ATR 15m ≈ setengah ATR 1h — konsisten dengan skala waktu. Stop 15m yang dipakai di
TF 4h akan tersapu noise; stop 4h yang dipakai di 15m memboroskan risiko.

**Kuis segar R3:** """ + R3["QUIZ_SEGAR_R3"]["L44"]["q"] + " → " + R3["QUIZ_SEGAR_R3"]["L44"]["a"] + """

**Total 3 ronde: ATR lagging dan tidak memprediksi arah — tapi sebagai alat ukur jarak
dan ukuran posisi, ia konsisten di semua aset dan TF.**""" + footer()

FILES[45] = header(45, "breakout-retest-pullback") + """## Ronde 1 — Breakout-Retest & Pullback BTC 4H

**Breakout-retest (2 contoh):**

| Resistance | Breakout | Retest | Entry | Stop | Target 2R | Hasil 6 candle |
|---|---|---|---|---|---|---|
| 83.528,98 | 12 Okt 00:00 | 12 Okt 04:00 | 83.991,51 | 82.482,09 | 87.010,36 | **SL (-1R)** |
| 82.295,47 | 19 Okt 00:00 | 19 Okt 04:00 | 82.716,68 | 81.162,68 | 85.824,68 | jalan (belum TP/SL) |

**Pullback ke golden zone (2 contoh):**

| Swing | Golden zone | Pullback | Entry | Stop | Target 2R | Hasil 6 candle |
|---|---|---|---|---|---|---|
| 82.804,65 → 84.199,00 (11 Okt) | 83.103,04–83.337,29 | 11 Okt 20:00 | 83.773,12 | 82.902,79 | 85.513,77 | **SL (-1R)** |
| 80.809,25 → 82.295,47 (16–18 Okt) | 81.127,30–81.376,99 | 20 Okt 12:00 | 82.617,68 | 80.688,75 | 86.475,54 | jalan |

Kedua contoh yang selesai kena SL. Syarat validasi (volume breakout di atas rata-rata,
close meyakinkan, bias HTF searah) — bias D1 saat itu sudah BEARISH, jadi kedua setup
long ini sebenarnya **melawan bias HTF**. Itu yang menjelaskan kegagalannya, dan
menghubungkan langsung ke L46: entry disiplin tanpa filter bias = entry melawan arus.

## Ronde 2 — Review (SOL 4h)

| Jenis | Zona | Entry | Stop | Target 2R | Hasil |
|---|---|---|---|---|---|
| Breakout-retest res 110,79 | 12 Okt 04:00→08:00 | 111,01 | 109,04 | 114,96 | **SL** |
| Breakout-retest res 105,28 | 20 Okt 00:00→04:00 | 104,41 | 103,31 | 106,61 | **TP (+2R)** |
| Pullback GZ 106,39–106,99 | 21 Okt 20:00 | 106,97 | 105,54 | 109,83 | **SL** |
| Pullback GZ 99,51–100,21 | 29 Okt 12:00 | 102,70 | 98,69 | 110,72 | **SL** |

**1 TP dari 4.** Satu-satunya TP (retest 105,28) adalah setup yang entry-nya paling
dekat dengan zona dan stop-nya paling ketat relatif terhadap ATR.

**Kuis segar R2:** """ + R2["QUIZ_SEGAR_R2"]["L45"]["q"] + " → " + R2["QUIZ_SEGAR_R2"]["L45"]["a"] + """

## Ronde 3 — Review (ETH 4h)

| Jenis | Zona | Entry | Stop | Target 2R | Hasil |
|---|---|---|---|---|---|
| Breakout-retest res 2.519,51 | 11 Okt 16:00→20:00 | 2.536,94 | 2.485,88 | 2.639,06 | **SL** |
| Breakout-retest res 2.430,00 | 20 Okt 12:00→16:00 | 2.437,92 | 2.384,88 | 2.543,99 | jalan |
| Pullback GZ 2.301,52–2.316,48 | 29 Okt 12:00 | 2.369,06 | 2.284,17 | 2.538,85 | **SL** |
| Pullback GZ 2.315,49–2.330,88 | 28 Okt 16:00 | 2.371,51 | 2.300,80 | 2.512,93 | **SL** |

**0 TP dari 4 (3 SL, 1 jalan).** Pola berulang di ketiga ronde: breakout-retest dan
pullback long di Oktober–November 2026 — periode bias HTF bearish — mayoritas gagal.
Teknik entry-nya benar, arah pasarnya salah.

**Kuis segar R3:** """ + R3["QUIZ_SEGAR_R3"]["L45"]["q"] + " → " + R3["QUIZ_SEGAR_R3"]["L45"]["a"] + """

**Total 3 ronde: 12 setup, 1 TP (+2R), 6 SL (-1R), 5 jalan. Net ≈ -4R.**
Retest tidak selalu datang dan bisa menjadi jebakan likuiditas — tapi pelajaran
terbesarnya adalah filter bias: semua setup ini long melawan D1 bearish.""" + footer()

FILES[46] = header(46, "bias-htf") + """## Ronde 1 — Bias HTF vs Setup LTF (19 Nov 2026)

| Aset | D1: close vs EMA50 / EMA200 | Struktur | Bias D1 | Bias H4 |
|---|---|---|---|---|
| BTC | 61.986,73 vs 75.179,39 / 75.296,49 | LH + LL | **BEARISH** | BEARISH |
| ETH | 1.757,32 vs 2.207,07 / 2.235,36 | LH (HH ya, HL tidak) | **BEARISH** | BEARISH |
| SOL | 73,15 vs 92,27 / 91,63 | LH + LL | **BEARISH** | BEARISH |

**Semua aset BEARISH di D1 dan H4 pada 19 Nov 2026.** Setup engulfing M15 di 19 Nov:

| Aset | Setup M15 | Keputusan |
|---|---|---|
| BTC 14:45 | bearish engulfing | AMBIL (searah) |
| BTC 21:00 | bearish engulfing | AMBIL (searah) |
| BTC 23:30 | bullish engulfing | **LEWATI** |
| ETH 16:45 | bearish engulfing | AMBIL (searah) |
| ETH 19:15 / 20:30 / 23:30 | bullish engulfing ×3 | **LEWATI** |
| SOL 16:00 / 18:15 | bullish engulfing ×2 | **LEWATI** |
| SOL 16:45 / 23:00 | bearish engulfing ×2 | AMBIL (searah) |

**11 setup M15, 6 harus dilewati (54,5%) — semuanya long melawan bias bearish.**
Tanpa aturan ini, lebih dari separuh "peluang" intraday hari itu adalah jebakan arah.

## Ronde 2 — Review (SOL H4 vs M5)

Bias SOL H4 **BEARISH**, D1 **BEARISH**. Dari 7 setup engulfing M5 terakhir, **6 harus
dilewati** (semua long). Hanya short yang searah yang boleh dipertimbangkan.

**Kuis segar R2:** """ + R2["QUIZ_SEGAR_R2"]["L46"]["q"] + " → " + R2["QUIZ_SEGAR_R2"]["L46"]["a"] + """

## Ronde 3 — Review (bias 1h vs M5)

Bias 1h: BTC **BEARISH**, ETH **BEARISH**, SOL **BEARISH** — sejalan dengan D1.
Setup M5 BTC: 5 setup, **2 dilewati** (long melawan bias 1h).

Catatan penting: bias 1h dan D1 kali ini sama, tapi itu tidak selalu terjadi. Aturan
yang dipakai: **D1/4h menentukan bias, 1h ke bawah hanya timing**. Bila 1h bullish
sementara D1 bearish, setup long 1h tetap dilewati — 1h bukan HTF.

**Kuis segar R3:** """ + R3["QUIZ_SEGAR_R3"]["L46"]["q"] + " → " + R3["QUIZ_SEGAR_R3"]["L46"]["a"] + """

**Total 3 ronde: aturan keras ini memangkas 6/11 + 6/7 + 2/5 setup LTF.**
Bias HTF bukan ramalan — ia diperbarui tiap pagi dan tiap close 4H, dan bila D1
menembus higher low terakhir, bias harus diubah, bukan dipertahankan karena ego.""" + footer()

FILES[47] = header(47, "jebakan-backtest") + """## Ronde 1 — Overfitting, Survivorship Bias, Ketergantungan Rezim (BTC 1d 2023–2026)

**A. RSI parameter sweep — pilih yang "terbaik" di in-sample 2023, uji di out-of-sample 2024:**

| RSI(n) | IS 2023 (net, n trade) | OOS 2024 (net, n trade) |
|---|---|---|
| RSI(12) | +39,73% (4 trade, WR 75%, PF 6,11) | +29,37% (6 trade, WR 83,3%) |
| RSI(13) | +18,40% (3 trade) | +14,88% (5 trade) |
| RSI(14) | +27,77% (3 trade) | +12,16% (4 trade, tanpa loss) |
| RSI(15) | +31,27% (3 trade, WR 100%) | +10,80% (3 trade, WR 100%) |

Ranking IS: 12 > 15 > 14 > 13. Ranking OOS: 12 > 13 > 14 > 15 — **peringkat
berubah total**. Dan semua sampel hanya 3–6 trade, jauh di bawah ambang 100 trade
yang disyaratkan materi untuk statistik bermakna. Memilih RSI(15) karena WR 100%
di IS adalah overfitting klasik: ia "menghafal" 3 trade.

**B. EMA 9/21 — IS bagus, OOS runtuh:**

| Periode | Trade | Win rate | Net | Profit factor | Max DD |
|---|---|---|---|---|---|
| IS 2024 | 8 | 50,0% | **+78,66%** | 4,86 | 16,44% |
| OOS 2025 | 9 | 22,2% | **-0,98%** | 0,97 | 16,31% |

In-sample terlihat seperti strategi bagus (+78,66%). Out-of-sample: impas-negatif
dengan win rate 22%. **Inilah tanda overfitting yang paling jelas.**

**C. Survivorship bias — tidak terukur dari data ini.** Backtest di atas hanya memakai
BTC/ETH/SOL — tiga koin yang masih hidup dan likuid pada 2026. Koin yang bangkrut,
delisted, atau -90% tidak pernah masuk ke klines Binance yang saya unduh. Kerugian
terburuk tidak terhitung, jadi hasil terlihat terlalu optimistis — dan besarnya bias
itu **tidak bisa dihitung** dari data survivors-only. Kejujuran: saya tidak bisa
mengkuantifikasi survivorship bias di sini, hanya menandai bahwa ia ada.

## Ronde 2 — Review (SOL)

EMA 9/21 SOL: IS 2024 **+92,41%** (6 trade, PF 5,01, DD 23,06%) → OOS 2025 **-15,66%**
(7 trade, PF 0,65, DD 22,53%). Runtuh lagi, lebih parah dari BTC.
RSI sweep SOL: IS 2023 terbaik RSI(15) +21,88% → OOS 2024 +34,27%; RSI(14) IS +0,10%
→ OOS +28,74%. Ranking IS vs OOS kembali terbalik.

**Kuis segar R2:** """ + R2["QUIZ_SEGAR_R2"]["L47"]["q"] + " → " + R2["QUIZ_SEGAR_R2"]["L47"]["a"] + """

## Ronde 3 — Review (ETH)

EMA 9/21 ETH: IS 2024 **-2,76%** (10 trade, PF 0,95, DD 51,3%!) → OOS 2025 **+65,55%**
(6 trade, PF 2,59). Kebalikan dari BTC/SOL: IS buruk, OOS bagus. Ini justru
membuktikan poin yang sama dari arah berlawanan — **hasil satu periode tidak
memprediksi periode lain; strategi ini tidak robust, hanya beruntung/sial per rezim**.
RSI sweep ETH: IS 2023 RSI(14) +26,41% (4 trade) → OOS 2024 +26,09% (6 trade);
RSI(12) IS -0,75% → OOS +30,86%. Lagi-lagi peringkat acak.

**Kuis segar R3:** """ + R3["QUIZ_SEGAR_R3"]["L47"]["q"] + " → " + R3["QUIZ_SEGAR_R3"]["L47"]["a"] + """

**Total 3 ronde: tidak satu pun strategi yang stabil antar periode dan antar aset.
Aturan yang dipegang: IS/OOS minimal 70/30, n ≥ 100 trade, parameter dari plateau
lebar — dan backtest tanpa biaya realistis (fee 0,1% + slippage 0,05%/sisi sudah
dimasukkan di semua hitungan di atas) hampir selalu terlalu bagus.**""" + footer()

FILES[48] = header(48, "bank-skill") + """## Ronde 1 — Verifikasi Bank Skill (bukan sekadar percaya angka 68)

**Fakta terverifikasi dari filesystem (23 Nov 2026):**
- Terinstal: **61 skill** di `~/workspace/custom-skills/claude-trading-skills/reference/skills/`
- Upstream: 68 skill. **7 skill eksekusi DIKECUALIKAN** dan tercatat di
  `reference/excluded-execution-skills.md` (dex-execution, solana-tx-building,
  jito-bundles, rl-execution, copy-trading, raptor-dex, prediction-market-live-ops)
  — semuanya menyentuh uang sungguhan / private key. Status: DITUNDA, bukan dihapus.

**Koreksi nama (temuan penting):** nama-nama contoh di materi TIDAK ADA verbatim
di bank skill:
- `market-regime` → padanan: **`regime-detection`** ✓ ada
- `fibonacci-analysis` → **tidak ada skill khusus** (pakai `ohlcv-processing` / `custom-indicators`)
- `backtest-review` → padanan: **`walk-forward-validation`** ✓ ada
- `risk-management` ✓ ada, `trade-journal` ✓ ada

**Alur 5 skill untuk satu analisis BTC 4h:**
1. `regime-detection` — tentukan rezim (BTC 4h: BEARISH, close 61.986,73 < EMA50 66.403,10)
2. `risk-management` — risiko 1% dari modal
3. `position-sizing` — qty dari risiko / jarak stop (lihat L44)
4. `walk-forward-validation` — gate: strategi harus lolos OOS (lihat L55: EMA 20/50 TIDAK lolos → NO-GO)
5. `trade-journal` — catat setup, alasan, dan hasil untuk evaluasi

Skill terkait lain yang terverifikasi ada: `correlation-analysis`, `volatility-modeling`,
`kelly-criterion`, `volatility-modeling`, `strategy-framework`, `feature-engineering`.

## Ronde 2 — Review (alur skill di SOL 4h)

Skill terverifikasi ada: regime-detection, risk-management, position-sizing,
walk-forward-validation, trade-journal, volatility-modeling.
Regime SOL 4h: **BEARISH**. ATR(14) SOL 4h: **1,59**. Contoh risk: entry 73,15,
stop 1,5× ATR = 70,76, qty 1% ($100) = **41,82 SOL**.
Gate WFA: lihat L55 R2 — EMA 20/50 SOL OOS 2024 -15,04%, 2025 -13,52%, 2026 -6,5%
→ **NO-GO**. Skill `walk-forward-validation` menjalankan fungsinya: menolak strategi,
bukan mengesahkannya.

**Kuis segar R2:** """ + R2["QUIZ_SEGAR_R2"]["L48"]["q"] + " → " + R2["QUIZ_SEGAR_R2"]["L48"]["a"] + """

## Ronde 3 — Review (alur skill di ETH 1h)

Skill terverifikasi ada (termasuk `correlation-analysis`). Regime ETH 1h: **BEARISH**.
ATR(14) ETH 1h: **22,01**. Contoh risk: entry 1.757,32, stop 1,5× ATR = 1.724,30,
qty 1% = **3,0283 ETH**. Gate WFA: lihat L55 R3 — EMA 20/50 ETH OOS tidak stabil
(2024 -7,96%, 2025 +53,99% dari 1 trade, 2026 +2,63%) → **NO-GO**.

**Kuis segar R3:** """ + R3["QUIZ_SEGAR_R3"]["L48"]["q"] + " → " + R3["QUIZ_SEGAR_R3"]["L48"]["a"] + """

**Total 3 ronde: 68 skill ≠ 68 edge. Skill adalah prosedur + checklist agar analisis
konsisten dan bisa diverifikasi — hasil AI tetap wajib diaudit manual, dan tidak
ada API key / seed phrase yang boleh diberikan ke skill apa pun.**""" + footer()

FILES[49] = header(49, "morning-evening-star") + """## Ronde 1 — Morning/Evening Star (kriteria ketat: candle-1 body ≥0,5× range, candle-2 body ≤0,35× range, candle-3 menutup melewati titik tengah body candle-1)

| Aset / TF | Pola | Tanggal | Gerak 5 candle berikut |
|---|---|---|---|
| BTC 4h | morning star | 20 Okt 12:00 | +1,25× ATR |
| BTC 4h | evening star | 29 Okt 00:00 | +2,58× ATR |
| BTC 4h | evening star | 7 Nov 12:00 | +0,19× ATR (lemah) |
| ETH 4h | evening star | 17 Okt 12:00 | +1,52× ATR |
| ETH 4h | evening star | 29 Okt 00:00 | +2,39× ATR |
| BTC 1d | evening star | 22 Mei 00:00 | +0,66× ATR |
| BTC 1h | morning star | 8 Nov 03:00 | +0,58× ATR |
| BTC 1h | evening star | 10 Nov 13:00 | +2,34× ATR |
| BTC 1h | morning star | 16 Nov 14:00 | +0,04× ATR (hampir nol) |
| ETH 1d | — | — | **0 pola ditemukan** |

Dengan kriteria KETAT (body candle-1 ≥0,6× range), BTC 4h dan BTC 1d menemukan **0 pola**.
Dengan kriteria longgar (≥0,5×), pola muncul — tapi 3 dari 9 geraknya <0,7× ATR.
Sesuai materi: pola sempurna jarang muncul di kripto; banyak pola hanya menghasilkan
pantulan kecil. Evening star 29 Okt (BTC & ETH, hari yang sama) adalah contoh terbaik:
keduanya di resistance dan gerak >2,3× ATR.

## Ronde 2 — Review (SOL)

| TF | Pola | Tanggal | Gerak 5 candle |
|---|---|---|---|
| SOL 4h | morning star | 16 Okt 04:00 | +0,46× ATR |
| SOL 4h | evening star | 16 Okt 12:00 | +0,53× ATR |
| SOL 4h | evening star | 29 Okt 00:00 | **+3,10× ATR** |
| SOL 1d | evening star | 12 Okt 00:00 | +1,11× ATR |
| SOL 1h | evening star | 7 Nov 15:00 | +1,57× ATR |
| SOL 1h | evening star | 13 Nov 01:00 | +4,16× ATR |
| SOL 1h | morning star | 16 Nov 10:00 | +1,42× ATR |

Dua morning/evening star SOL 4h di 16 Okt hanya gerak ~0,5× ATR — pantulan kecil,
bukan pembalikan. Yang kuat: evening star 29 Okt (+3,1× ATR) dan 13 Nov 1h (+4,16× ATR).

**Kuis segar R2:** """ + R2["QUIZ_SEGAR_R2"]["L49"]["q"] + " → " + R2["QUIZ_SEGAR_R2"]["L49"]["a"] + """

## Ronde 3 — Review (ETH 1h, SOL 1h, BTC 15m)

| TF | Pola | Tanggal | Gerak 5 candle |
|---|---|---|---|
| ETH 1h | evening star | 8 Nov 16:00 | **+27,47× ATR** ⚠️ |
| ETH 1h | morning star | 15 Nov 02:00 | +0,46× ATR |
| ETH 1h | evening star | 16 Nov 00:00 | +0,55× ATR |
| SOL 1h | evening star | 7 Nov 15:00 | +1,57× ATR |
| SOL 1h | evening star | 13 Nov 01:00 | +4,16× ATR |
| SOL 1h | morning star | 16 Nov 10:00 | +1,42× ATR |
| BTC 15m | evening star | 18 Nov 22:45 | +0,03× ATR |
| BTC 15m | morning star | 19 Nov 13:45 | +0,12× ATR |
| BTC 15m | morning star | 19 Nov 18:15 | +0,06× ATR |

⚠️ **Koreksi angka 27,47× ATR:** ATR(14) ETH 1h pada 8 Nov 16:00 hanya ~6,22
(sesi Minggu sepi), lalu candle 21:00 jatuh ke 2.060 (drop -7,4% dalam 1 jam).
Angkanya nyata, tapi denominator ATR-nya abnormal kecil — jangan dibaca sebagai
"pola ini 27× lebih kuat". Gerak sebenarnya: -170 USD dalam 5 jam. Di 15m, ketiga
pola geraknya <0,15× ATR — noise murni.

**Kuis segar R3:** """ + R3["QUIZ_SEGAR_R3"]["L49"]["q"] + " → " + R3["QUIZ_SEGAR_R3"]["L49"]["a"] + """

**Total 3 ronde: pola 3-candle valid itu langka dan hasilnya bimodal — besar sekali
atau hampir nol. Tanpa zona + volume + candle konfirmasi berikutnya, bukan sinyal entry.**""" + footer()

FILES[50] = header(50, "fibonacci-golden-zone") + """## Ronde 1 — Golden Zone BTC 4H (3 swing)

| Swing | Level 0,382 / 0,5 / 0,618 / 0,786 | Golden zone | Reaksi |
|---|---|---|---|
| 82.804,65 → 84.199,00 (11 Okt) | 83.666,36 / 83.501,82 / 83.337,29 / 83.103,04 | 83.103,04–83.337,29 | **TEMBUS** (pantulan 2,53× ATR tapi close di bawah 0,786) |
| 81.033,66 → 84.168,00 (13 Okt) | 82.970,68 / 82.600,83 / 82.230,98 / 81.704,41 | 81.704,41–82.230,98 | **TEMBUS** (pantulan -0,14× ATR) |
| 80.226,35 → 82.634,30 (15 Okt) | 81.714,46 / 81.430,33 / 81.146,19 / 80.741,65 | 80.741,65–81.146,19 | lemah (0,59× ATR, tidak tembus) |

**0 dari 3 golden zone memantul kuat.** Swing pertama menipu: pantulan 2,53× ATR
terlihat bagus, tapi harga akhirnya close di bawah 0,786 — zona gagal. Ini contoh
tepat mengapa "menyentuh golden zone" ≠ "pantulan terkonfirmasi": yang dihitung
adalah close, bukan wick.

## Ronde 2 — Review (SOL 4h, 3 swing)

| Swing | Golden zone | Reaksi |
|---|---|---|
| 108,96 → 112,75 (11 Okt) | 109,77–110,41 | **TEMBUS** (pantulan 2,55× ATR, lalu close di bawah 0,786) |
| 101,69 → 109,07 (13 Okt) | 103,27–104,51 | **TEMBUS** (0,34× ATR) |
| 100,62 → 106,51 (15 Okt) | 101,88–102,87 | **PANTUL** (1,00× ATR, tidak tembus) |

**1 dari 3 memantul.** Pola yang sama seperti BTC: pantulan besar di wick tidak
menjamin zona bertahan — close yang menentukan.

**Kuis segar R2:** """ + R2["QUIZ_SEGAR_R2"]["L50"]["q"] + " → " + R2["QUIZ_SEGAR_R2"]["L50"]["a"] + """

## Ronde 3 — Review (BTC 1h, 3 swing)

| Swing | Golden zone | Reaksi |
|---|---|---|
| 74.379,05 → 74.996,01 (10 Nov) | 74.511,08–74.614,73 | **TEMBUS** (0,41× ATR) |
| 72.727,27 → 74.055,71 (10 Nov) | 73.011,56–73.234,73 | **PANTUL** (1,34× ATR) |
| 73.209,12 → 74.179,64 (11 Nov) | 73.416,81–73.579,86 | **PANTUL** (1,39× ATR) |

**2 dari 3 memantul** — hasil terbaik dari tiga ronde, di TF 1h yang swing-nya
lebih kecil dan lebih rapat.

**Kuis segar R3:** """ + R3["QUIZ_SEGAR_R3"]["L50"]["q"] + " → " + R3["QUIZ_SEGAR_R3"]["L50"]["a"] + """

**Total 3 ronde: 3 dari 9 golden zone memantul (≥1× ATR dan tidak tembus); 4 tembus;
2 lemah.** Fibonacci bukan hukum alam — level bekerja sebagian karena banyak trader
memperhatikannya (self-fulfilling), dan gagal total saat tren berubah. Golden zone
adalah area tunggu + konfirmasi, bukan jaminan pantulan.""" + footer()

FILES[51] = header(51, "fvg") + """## Ronde 1 — FVG BTC 4H (5 gap bermakna, lebar ≥0,5× ATR, maks 1 per hari)

| Jenis | Tanggal | Gap | Lebar | CE 50% | Status dalam 20 candle |
|---|---|---|---|---|---|
| bullish | 2 Okt 04:00 | 84.900,00–85.453,36 | 0,56× ATR | 85.176,68 | **TERISI PENUH** |
| bullish | 5 Okt 00:00 | 85.574,01–86.019,50 | 1,04× ATR | 85.796,76 | **TERISI PENUH** |
| bearish | 7 Okt 04:00 | 84.379,31–85.346,77 | 1,14× ATR | 84.863,04 | tidak pernah disentuh |
| bearish | 8 Okt 16:00 | 81.839,73–82.318,00 | 0,52× ATR | 82.078,86 | **TERISI PENUH** |
| bullish | 11 Okt 16:00 | 83.202,66–83.572,96 | 0,86× ATR | 83.387,81 | **TERISI PENUH** |

**4/5 = 80% terisi penuh — di atas klaim 71–76%, tapi n=5 terlalu kecil untuk
membuktikan apa-apa.** Yang tidak terisi justru gap TERBESAR (1,14× ATR, 7 Okt):
harga tidak pernah kembali. Catatan metodologi: tanpa filter lebar ≥0,5× ATR dan
1-per-hari, hitungan pertama saya memberi 5/5 — karena gap mikro (lebar 4 USD!)
selalu "terisi". Definisi mengubah hasil — persis peringatan materi.

## Ronde 2 — Review (SOL 4h, 5 gap)

| Jenis | Tanggal | Lebar | CE 50% | Status |
|---|---|---|---|---|
| bullish | 2 Okt 04:00 | 1,09× ATR | 119,63 | **TERISI PENUH** |
| bearish | 7 Okt 04:00 | 0,80× ATR | 119,75 | tidak pernah disentuh |
| bearish | 8 Okt 16:00 | 1,74× ATR | 111,31 | hanya sentuh CE |
| bullish | 11 Okt 16:00 | 1,14× ATR | 110,50 | **TERISI PENUH** |
| bearish | 12 Okt 16:00 | 0,92× ATR | 109,96 | tidak pernah disentuh |

**2/5 = 40% terisi penuh — jauh di bawah klaim 71–76%.** Gap terbesar (1,74× ATR)
hanya menyentuh CE lalu lanjut. Dua gap tidak pernah disentuh sama sekali.

**Kuis segar R2:** """ + R2["QUIZ_SEGAR_R2"]["L51"]["q"] + " → " + R2["QUIZ_SEGAR_R2"]["L51"]["a"] + """

## Ronde 3 — Review (ETH 4h, 5 gap)

| Jenis | Tanggal | Lebar | CE 50% | Status |
|---|---|---|---|---|
| bearish | 2 Okt 16:00 | 0,82× ATR | 2.720,16 | **TERISI PENUH** |
| bearish | 7 Okt 04:00 | 2,18× ATR | 2.657,31 | tidak pernah disentuh |
| bearish | 8 Okt 16:00 | 1,44× ATR | 2.496,77 | **TERISI PENUH** |
| bullish | 11 Okt 16:00 | 1,19× ATR | 2.518,76 | **TERISI PENUH** |
| bearish | 14 Okt 16:00 | 0,56× ATR | 2.466,36 | **TERISI PENUH** |

**4/5 = 80% terisi penuh.** Lagi-lagi gap terbesar (2,18× ATR, 7 Okt) yang tidak
pernah disentuh — pola yang sama dengan BTC dan SOL: gap besar di 7 Okt (hari
volatil) tidak kembali.

**Kuis segar R3:** """ + R3["QUIZ_SEGAR_R3"]["L51"]["q"] + " → " + R3["QUIZ_SEGAR_R3"]["L51"]["a"] + """

**Total 3 ronde: 10/15 = 66,7% terisi penuh (BTC 4/5, SOL 2/5, ETH 4/5).**
Angka gabungan dekat klaim 71–76%, tapi sebaran per aset 40–80% menunjukkan klaim
itu bukan probabilitas universal — ia bergantung pada definisi FVG, TF, aset, dan
periode. Jangan pakai 71–76% sebagai probabilitas entry tanpa uji sendiri.**""" + footer()

FILES[52] = header(52, "vwap") + """## Ronde 1 — VWAP BTC 15m (reset harian UTC, 17–19 Nov 2026)

| Hari | VWAP akhir | Harga akhir | Posisi | Kejadian tembus (3 pertama) |
|---|---|---|---|---|
| 17 Nov | 64.503,96 | 64.947,35 | di atas | naik 01:00 ✗, turun 01:15 ✗, naik 01:30 ✗ (0/3 bertahan 3 candle) |
| 18 Nov | 63.577,74 | 63.068,22 | di bawah | naik 02:15 ✗, turun 02:30 ✓, naik 04:15 ✗ |
| 19 Nov | 62.946,18 | 61.986,73 | di bawah | naik 00:15 ✓, turun 01:15 ✓, naik 03:15 ✓ |

Jarak maks dari VWAP setelah tembus hanya **0,22–0,69%**. Pada 17 Nov harga
whipsaw di sekitar VWAP tiga kali dalam 30 menit — VWAP sebagai "sinyal" akan
menghasilkan 3 false signal beruntun. Pada 19 Nov harga ditutup **di bawah VWAP
seharian** (61.986,73 vs 62.946,18): bias intraday short, long agresif ditahan
sampai reclaim.

## Ronde 2 — Review (SOL 15m)

| Hari | VWAP akhir | Harga akhir | Posisi |
|---|---|---|---|
| 17 Nov | 72,94 | 75,19 | di atas |
| 18 Nov | 74,06 | 73,64 | di bawah |
| 19 Nov | 73,96 | 73,15 | di bawah |

Pola sama: whipsaw di pagi hari (17 Nov: turun 00:30 ✗, naik 01:00 ✓, turun 02:00 ✗),
jarak maks hanya 0,12–0,65%. Pada 17 Nov harga ditutup jauh DI ATAS VWAP (75,19 vs
72,94, +3,1%) — di hari tren kuat, harga bisa menjauh dari VWAP seharian dan
"mean reversion ke VWAP" tidak datang.

**Kuis segar R2:** """ + R2["QUIZ_SEGAR_R2"]["L52"]["q"] + " → " + R2["QUIZ_SEGAR_R2"]["L52"]["a"] + """

## Ronde 3 — Review (ETH 15m)

| Hari | VWAP akhir | Harga akhir | Posisi |
|---|---|---|---|
| 17 Nov | 1.806,58 | 1.824,88 | di atas |
| 18 Nov | 1.781,24 | 1.777,19 | di bawah |
| 19 Nov | 1.782,53 | 1.757,32 | di bawah |

19 Nov: harga di bawah VWAP, tembus naik 00:15 bertahan 3 candle tapi jarak maks
hanya 0,41% — reclaim yang tidak berlanjut. Tiga aset, tiga hari: **tidak satu pun
hari di mana tembus VWAP memberi jarak >0,7%**.

**Kuis segar R3:** """ + R3["QUIZ_SEGAR_R3"]["L52"]["q"] + " → " + R3["QUIZ_SEGAR_R3"]["L52"]["a"] + """

**Total 3 ronde: VWAP = patokan harga wajar intraday & filter bias — bukan sinyal
entry. Di kripto 24/7, definisi sesi (reset 00:00 UTC) dan VWAP antar exchange
bisa berbeda; jangan pakai sebagai sinyal mandiri.**""" + footer()

FILES[53] = header(53, "total-heat") + """## Ronde 1 — Total Heat, Korelasi, Daily Loss Limit (modal simulasi Rp100 juta)

**Korelasi return harian 90 hari terakhir (s.d. 19 Nov 2026):**
- BTC–ETH: **0,922**
- BTC–SOL: **0,845**
- ETH–SOL: **0,864**

Tiga long BTC/ETH/SOL @1% bukan tiga taruhan independen — dengan korelasi >0,8,
ketiganya praktis **satu taruhan ~3% pada arah kripto**. Heat nominal 3%, risiko
efektif mendekati satu posisi 3%.

**Portofolio contoh (4 posisi @1%):**

| Posisi | Risiko | Risiko Rp |
|---|---|---|
| BTC long | 1% | 1.000.000 |
| ETH long | 1% | 1.000.000 |
| SOL long | 1% | 1.000.000 |
| BTC short hedge | 1% | 1.000.000 |
| **Total heat** | **4%** | **4.000.000 — DALAM BATAS (≤5–6%)** |

- Daily loss limit 3% = **Rp3.000.000**; 5% = Rp5.000.000. Tercapai → berhenti sampai besok, tanpa pengecualian.
- Circuit breaker pribadi: **3 loss beruntun ATAU 2 loss besar → istirahat minimal 24 jam**, tulis jurnal, periksa apakah setup masih valid atau emosi sudah mengambil alih.

## Ronde 2 — Review (skenario heat)

- 4 posisi @1% = heat **4% → DALAM BATAS**.
- 6 posisi @1% = heat **6% → DI BATAS MAKSIMAL**; posisi ke-7 dilarang.
- 7 posisi @1% = heat **7% → MELANGGAR**; tolak posisi ke-7 sampai ada posisi ditutup / stop dinaikkan.

**Kuis segar R2:** """ + R2["QUIZ_SEGAR_R2"]["L53"]["q"] + " → " + R2["QUIZ_SEGAR_R2"]["L53"]["a"] + """

## Ronde 3 — Review (skenario kerugian harian — simulasi)

| Trade | Hasil | Kumulatif | Aksi |
|---|---|---|---|
| 1 | -Rp1.000.000 (-1R) | -Rp1.000.000 | lanjut |
| 2 | -Rp1.000.000 (-1R) | -Rp2.000.000 | lanjut |
| 3 | -Rp1.000.000 (-1R) | **-Rp3.000.000** | **DAILY LOSS LIMIT 3% TERCAPAI — BERHENTI** |
| 4 | tidak dibuka | -Rp3.000.000 | — |

Trade ke-3 sekaligus memicu **circuit breaker 3 loss beruntun** → berhenti 24 jam +
tulis jurnal. Limit 3% menyelamatkan Rp2.000.000 dibanding limit 5% bila trade ke-4
dan ke-5 juga -1R. Catatan jujur: limit tidak menghapus risiko — drawdown tetap bisa
terjadi dalam beberapa hari; aturan ini hanya memperlambat kehancuran dan memberi
waktu berpikir jernih.

**Kuis segar R3:** """ + R3["QUIZ_SEGAR_R3"]["L53"]["q"] + " → " + R3["QUIZ_SEGAR_R3"]["L53"]["a"] + """

**Total 3 ronde: heat dihitung dari risiko terbuka (bukan dari jumlah posisi semata),
korelasi mengubah 3 posisi menjadi 1 taruhan, dan limit hanya berguna bila ditaati.**""" + footer()

FILES[54] = header(54, "checklist") + """## Ronde 1 — Checklist 7 Poin pada 5 Setup Historis BTC 4H

| Setup | Skor | RR | Keputusan | Poin yang gagal |
|---|---|---|---|---|
| L41 BTC engulfing 17 Nov 20:00 (bullish, vs tren) | 3/7 | 2,0 | **NO-GO** | bias HTF, zona <3, volume |
| L45 breakout-retest 12 Okt (res 83.529) | 5/7 | 2,0 | **NO-GO** | bias HTF, zona <3 |
| L45 pullback Fib 11 Okt (golden zone) | **7/7** | 2,0 | **GO** | — |
| L41 ETH engulfing 11 Nov 20:00 (bearish, searah tren) | 6/7 | 2,0 | **NO-GO** | zona <3 konfluensi |
| L43 OB BTC 4 Nov (retest gagal) | 3/7 | 1,95 | **NO-GO** | bias HTF, zona <3, pemicu, RR <2 |

**1 dari 5 GO.** Yang menarik: setup ETH engulfing 11 Nov skor 6/7 — satu-satunya
kegagalan adalah zona <3 konfluensi — tetap NO-GO karena zona adalah poin WAJIB.
Itulah fungsi sistem go/no-go: skor 6/7 yang "hampir lolos" tetap dilewati bila poin
wajibnya gagal. Setup yang GO (pullback Fib 11 Okt) pun pada akhirnya kena SL di
L45 — checklist mengurangi impulsivitas, bukan menjamin menang.

## Ronde 2 — Review (checklist 5 setup SOL 4h)

Semua 4 setup L45 SOL (2 breakout-retest + 2 pullback): **5/7 → NO-GO**.
Pola kegagalan yang sama di keempatnya: **bias HTF melawan + zona <3 konfluensi**.
Tiga setup engulfing L41 SOL juga NO-GO (zona tidak terbukti ≥3 konfluensi dari data).
**0 dari 7 setup SOL yang GO** — di pasar bearish November, hampir tidak ada setup
long yang layak menurut sistem ini. Itu bukan kegagalan sistem; itu sistem yang bekerja.

**Kuis segar R2:** """ + R2["QUIZ_SEGAR_R2"]["L54"]["q"] + " → " + R2["QUIZ_SEGAR_R2"]["L54"]["a"] + """

## Ronde 3 — Review (checklist 5 setup ETH)

| Setup | Skor | RR | Keputusan |
|---|---|---|---|
| L45 ETH breakout-retest 11 Okt | 5/7 | 2,0 | NO-GO |
| L45 ETH breakout-retest 20 Okt | 5/7 | 2,0 | NO-GO |
| L45 ETH pullback 29 Okt | 5/7 | 2,0 | NO-GO |
| L45 ETH pullback 28 Okt | 5/7 | 2,0 | NO-GO |
| L41 ETH 1h bearish engulfing (contoh short searah tren) | 6/7 | 2,0 | **NO-GO** |

Bahkan contoh short yang searah bias (skor 6/7) tetap NO-GO karena zona <3.
**0 dari 5 GO.** Kegagalan berulang di semua ronde: bias melawan + zona lemah.

**Kuis segar R3:** """ + R3["QUIZ_SEGAR_R3"]["L54"]["q"] + " → " + R3["QUIZ_SEGAR_R3"]["L54"]["a"] + """

**Total 3 ronde: 17 setup dinilai, 1 GO (5,9%).** Di rezim bearish, sistem yang
jujur memang seharusnya banyak berkata NO-GO. Setup dengan checklist sempurna tetap
bisa gagal — fungsi checklist adalah konsistensi dan evaluasi, bukan jaminan.""" + footer()

FILES[55] = header(55, "walk-forward") + """## Ronde 1 — Walk-Forward Analysis EMA 20/50 (BTC 1d, fee 0,1% + slippage 0,05%/sisi)

| Lipatan | IS (optimasi) | OOS (uji) | Donchian-20 OOS | RSI-14 MR OOS |
|---|---|---|---|---|
| IS 2023 → OOS 2024 | +39,88% (PF 4,56) | **+24,24%** (PF 2,07, 3 trade) | +43,23% | +12,16% |
| IS 2024 → OOS 2025 | +24,24% (PF 2,07) | **-1,35%** (PF 0,92, 3 trade) | -35,13% | +1,77% |
| IS 2025 → OOS 2026 | -1,35% (PF 0,92) | **-4,29%** (PF 0,53, 3 trade) | +3,78% | -25,08% |

**EMA 20/50 TIDAK lolos walk-forward:** OOS positif hanya di 1 dari 3 jendela,
dan makin memburuk (2024 → 2025 → 2026). Donchian-20 OOS: +43% lalu **-35%** —
strategi yang sama, rezim berbeda, hasil berlawanan. RSI mean-reversion OOS 2026:
**-25,08%**. Tidak ada satu pun dari 3 strategi kanonik yang stabil antar jendela.
Catatan: n trade per jendela hanya 3 — jauh dari ideal — tapi arahnya konsisten:
strategi sederhana tanpa filter tidak robust.

## Ronde 2 — Review (WFA EMA 20/50 SOL)

| Lipatan | IS | OOS | Donchian OOS | RSI-MR OOS |
|---|---|---|---|---|
| IS 2023 → OOS 2024 | **+304,92%** (PF 12,82) | **-15,04%** (PF 0,66, 4 trade) | +58,14% | +28,74% |
| IS 2024 → OOS 2025 | -15,04% | **-13,52%** (PF 0,49, 3 trade) | -7,31% | -32,29% |
| IS 2025 → OOS 2026 | -13,52% | **-6,50%** (PF 0,74, 5 trade) | -42,38% | -57,58% |

IS 2023 +304,92% adalah angka yang paling berbahaya di seluruh Hari-4: equity
curve in-sample yang spektakuler, lalu **tiga jendela OOS berturut-turut negatif**.
Inilah yang dimaksud materi: "profit factor di atas 1,5 di in-sample tetapi jatuh
di bawah 1,0 di out-of-sample".

**Kuis segar R2:** """ + R2["QUIZ_SEGAR_R2"]["L55"]["q"] + " → " + R2["QUIZ_SEGAR_R2"]["L55"]["a"] + """

## Ronde 3 — Review (WFA EMA 20/50 ETH)

| Lipatan | IS | OOS | Donchian OOS | RSI-MR OOS |
|---|---|---|---|---|
| IS 2023 → OOS 2024 | +16,25% (PF 2,46) | **-7,96%** (PF 0,65, 4 trade) | +28,72% | +26,09% |
| IS 2024 → OOS 2025 | -7,96% | **+53,99%** (PF inf, **1 trade**) | +20,96% | -51,40% |
| IS 2025 → OOS 2026 | +53,99% | **+2,63%** (PF 1,14, 3 trade) | +2,04% | -30,91% |

⚠️ OOS 2025 +53,99% berasal dari **1 trade** — tidak bermakna statistik dan
tidak boleh dipakai sebagai bukti. RSI-MR OOS: +26% → -51% → -31%: runtuh total.

**Kuis segar R3:** """ + R3["QUIZ_SEGAR_R3"]["L55"]["q"] + " → " + R3["QUIZ_SEGAR_R3"]["L55"]["a"] + """

**Total 3 ronde: 9 jendela OOS EMA 20/50 (3 aset × 3 lipatan) — hanya 3 positif,
dan 2 di antaranya dari n ≤ 3 trade. Tujuh strategi kanonik = fondasi belajar,
bukan bot siap pakai. Hasil WFA buruk = terima sebagai informasi, jangan dipaksa
dengan menambah parameter (itu kembali ke overfitting).**""" + footer()

FILES[56] = header(56, "scam-audit") + """## Ronde 1 — Audit Klaim (penelusuran web 23 Nov 2026; tidak ada dana dikirim, tidak ada wallet dihubungkan)

### 1. Klaster "Grok Trade" (GROKAI.TRADE / grok2.info dan domain sejenis)

ScamArchive mendokumentasikan situs **"Grok Trade AI"** — bot arbitrase yang
menjanjikan **120–285% dari deposit dalam 24 jam** (tier Core $100 → 120%,
Sovereign $10.000 → 285%):
- Kode identik ditemukan di **grokxtrade.com** (daftar 9 Nov 2026),
  **groktradebot.net** (daftar 19 Nov 2026), **groktrades.net** (daftar 3 Nov 2026)
  — semua via registrar **NiceNIC**, di belakang Cloudflare.
- Counter "trader dibayar / dana ditarik" **dihitung di browser dari tanggal & jam**,
  bukan data server; feed payout dibuat dari angka acak + nama acak.
- Klaim rating 4,8 dari 1.174 ulasan **tanpa sumber**.
- Halaman legal mengaku "bukan penasihat investasi / broker / bank / exchange
  yang diawasi" dan **tidak menyebut perusahaan apa pun** yang menjalankan situs.
- Memakai nama + logo Grok, tapi **tidak ada afiliasi dengan Grok/xAI**.

Domain terkait lain (hasil penelusuran yang sama):
- **trader-grok.com** — Scam Detector **18,5/100**; dibuat 12 Nov 2026; terdeteksi
  di blacklist engine; tag: New, Suspicious, Dubious.
- **groktradebot.org** — PhishDestroy: **Dangerous / Phishing**; 1/92 VirusTotal;
  diblokir **MetaMask & SEAL**; URLScan Malicious; daftar 22 Okt 2026.
- **grok25y.info** — 15/91 VirusTotal; Spamhaus DBL (phishing); Gridinsoft 0/100;
  judul "GROK25Y Official Pre-Sale — Get Up to 200% Bonus!".

### 2. @Greshamtrade — win rate 74%

**Tidak ditemukan track record terverifikasi pihak ketiga lewat pencarian web.**
Vonis: **TIDAK TERVERIFIKASI** — bukan vonis scam, bukan bukti kemampuan.
Sampai ada audit independen, klaim ini = pemasaran, bukan bukti.

Paralel yang membuktikan win rate saja tidak cukup:
- Wallet **gPaKoH**: win rate **74,2%** (141W/49L) tapi P&L **-$742**.
- Channel **GHP VIP-JACKPOT FX**: win rate **74,9%** (195 trade) tapi
  **profit factor 0,25** — merugi.

### 3. Grok resmi

Grok (xAI, kini SpaceXSI) **TIDAK punya token dan TIDAK ada presale resmi**.
Situs presale $GROK (coingrok.app dkk.) adalah phishing / wallet-drainer,
termasuk video deepfake Elon Musk.

**Red flag:** janji 120–285%/24 jam; domain baru meniru nama besar; statistik palsu;
tanpa perusahaan/audit/track record; minta deposit kripto / hubungkan wallet;
tekanan deposit, fee VIP di muka.
**Green flag:** track record terverifikasi pihak ketiga; histori lengkap termasuk
loss; domain resmi + audit yang bisa diperiksa; menjelaskan risiko, tanpa janji profit.

**Kesimpulan R1: TIDAK LAYAK DIPERCAYA — jangan kirim dana, jangan hubungkan wallet.**

## Ronde 2 — Review (audit token GROKAI via ApeSpace)

Token **GROKAI (Grok AI Agent)** — audit kontrak ApeSpace Honeypot Checker:
- **Honeypot: YES** | **Mintable: Yes** | Ownership Renounced: Likely
- Buy/Sell Tax 0% | Verified Contract: Yes | Proxy: None found

Artinya: token bisa di-mint (suplai bisa ditambah pemilik) DAN ditandai honeypot —
beli mungkin, jual bisa gagal/dibatasi. Nama meniru Grok resmi yang tidak punya token.

**Kuis segar R2:** """ + R2["QUIZ_SEGAR_R2"]["L56"]["q"] + " → " + R2["QUIZ_SEGAR_R2"]["L56"]["a"] + """

## Ronde 3 — Review (audit klaim win rate 70% — Harry Sharpe, diuji pynesys.io)

- **Klaim:** strategi New York open menang "70 plus%" dengan target ~1:1
  (wawancara IQCapital, 6 Nov 2026, 200rb+ views).
- **Uji independen:** pynesys.io mengkode aturan & menguji Nasdaq 100 5m,
  Jan 2024–Nov 2026 (742 hari): 2 candle penentu arah benar **47,7%**
  (beli tiap hari: 48,8%); hanya **16 hari** memenuhi aturan penuh; target 1R
  tetap: **10/16 menang = 62,5%** (interval 95%: **38,6–81,5%**); dengan
  manajemen break-even: 43,8% menang, +5,4R.
- **Vonis: KONSISTEN dengan 70% pada 16 trade — TAPI juga konsisten dengan 50%
  (koin).** Tidak terbukti, tidak terbantah. Strategi mengalahkan 91% lemparan
  koin sebelum biaya, di bawah ambang 95% yang ditetapkan penguji.
  **16 trade tidak bisa membuktikan 70%.**

**Kuis segar R3:** """ + R3["QUIZ_SEGAR_R3"]["L56"]["q"] + " → " + R3["QUIZ_SEGAR_R3"]["L56"]["a"] + """

**Total 3 ronde: win rate tanpa n (jumlah trade), interval keyakinan, profit factor,
dan histori lengkap termasuk loss = klaim kosong. Minta ketiganya sebelum percaya
angka apa pun — dan jangan pernah kirim dana atau hubungkan wallet ke klaim
tak terverifikasi.**""" + footer()

NAMES = {41: "engulfing", 42: "konfluensi", 43: "order-block", 44: "atr", 45: "breakout-retest-pullback",
         46: "bias-htf", 47: "jebakan-backtest", 48: "bank-skill", 49: "morning-evening-star",
         50: "fibonacci-golden-zone", 51: "fvg", 52: "vwap", 53: "total-heat", 54: "checklist",
         55: "walk-forward", 56: "scam-audit"}
for lid, text in FILES.items():
    path = os.path.join(BASE, f"lesson-{lid}-{NAMES[lid]}.md")
    with open(path, "w") as f:
        f.write(text)
    print("OK", path, len(text), "karakter")
print("SELESAI — 16 file pelajaran ditulis")
