# Pelajaran 49 — Morning Star dan Evening Star: Pola Tiga Candle Pembalikan (Hari-4, 23 Nov 2026)

**Track:** Fondasi & Candlestick | **Level:** Lanjut | **XP:** 50

**Ringkasan materi:** Morning star adalah pola tiga candle pembalikan naik di support, sedangkan evening star adalah pola tiga candle pembalikan turun di resistance.

**Kuis Ronde 1:** Morning star yang valid terdiri dari...
   - [0] Candle bearish besar, candle kecil, lalu candle bullish besar yang menutup di atas titik tengah candle pertama
   - [1] Tiga candle hijau kecil berturut-turut di tengah range
   - [2] Satu doji saja tanpa candle sebelum dan sesudahnya
   - [3] Candle bearish besar diikuti candle bearish yang lebih besar
**Jawaban benar: [0] Candle bearish besar, candle kecil, lalu candle bullish besar yang menutup di atas titik tengah candle pertama** (quizCorrect=true)

**Status: Mahir (3 ronde, terverifikasi dari data klines Binance s.d. 19 Nov 2026 — jendela crash 20–21 Nov DIKECUALIKAN).**

## Ronde 1 — Morning/Evening Star (kriteria ketat: candle-1 body ≥0,5× range, candle-2 body ≤0,35× range, candle-3 menutup melewati titik tengah body candle-1)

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

**Kuis segar R2:** Morning/evening star SOL 4h — berapa yang geraknya >=1 ATR dalam 5 candle? → 1 dari 3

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

**Kuis segar R3:** Morning star valid wajib candle ke-3 menutup di atas titik tengah body candle pertama — berapa pola ETH 1h yang memenuhi ini DAN gerak >=1 ATR? → 1 dari 3

**Total 3 ronde: pola 3-candle valid itu langka dan hasilnya bimodal — besar sekali
atau hampir nol. Tanpa zona + volume + candle konfirmasi berikutnya, bukan sinyal entry.**
---
*Paper trading saja — tidak ada live real-money, tidak ada API key.*
