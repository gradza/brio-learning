# Pelajaran 51 — Fair Value Gap (FVG), Consequent Encroachment, dan Data Jujur 71–76% Terisi (Hari-4, 23 Nov 2026)

**Track:** Struktur Pasar & Smart Money | **Level:** Lanjut | **XP:** 50

**Ringkasan materi:** FVG adalah celah ketidakseimbangan tiga candle yang sering diuji ulang, dengan consequent encroachment di 50 persen gap sebagai level mitigasi pertama, tetapi angka pengisiannya bukan jaminan.

**Kuis Ronde 1:** Apa itu consequent encroachment (CE) pada FVG?
   - [0] Level 50 persen dari FVG yang sering dipakai sebagai titik mitigasi pertama
   - [1] High tertinggi dari seluruh tren naik
   - [2] Level Fibonacci 0,236 dari swing terakhir
   - [3] Stop loss yang selalu berada 2 kali ATR
**Jawaban benar: [0] Level 50 persen dari FVG yang sering dipakai sebagai titik mitigasi pertama** (quizCorrect=true)

**Status: Mahir (3 ronde, terverifikasi dari data klines Binance s.d. 19 Nov 2026 — jendela crash 20–21 Nov DIKECUALIKAN).**

## Ronde 1 — FVG BTC 4H (5 gap bermakna, lebar ≥0,5× ATR, maks 1 per hari)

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

**Kuis segar R2:** FVG SOL 4h: 2/5 terisi penuh dalam 20 candle — apakah ini membuktikan klaim 71-76%? → 2/5 = 40%, n=5 terlalu kecil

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

**Kuis segar R3:** FVG ETH 4h: 4/5 terisi penuh. Gabung R1+R2+R3 (BTC 4/5, SOL 2/5, ETH 4/5) — berapa % total dan apa artinya untuk klaim 71-76%? → total 10/15 = 67% — dekat klaim tapi n kecil & definisi memengaruhi

**Total 3 ronde: 10/15 = 66,7% terisi penuh (BTC 4/5, SOL 2/5, ETH 4/5).**
Angka gabungan dekat klaim 71–76%, tapi sebaran per aset 40–80% menunjukkan klaim
itu bukan probabilitas universal — ia bergantung pada definisi FVG, TF, aset, dan
periode. Jangan pakai 71–76% sebagai probabilitas entry tanpa uji sendiri.**
---
*Paper trading saja — tidak ada live real-money, tidak ada API key.*
