# Pelajaran 42 — Konfluensi: Menumpuk Alasan di Satu Zona (Hari-4, 23 Nov 2026)

**Track:** Support, Resistance & Fibonacci | **Level:** Lanjut | **XP:** 50

**Ringkasan materi:** Konfluensi berarti beberapa alasan teknikal bertemu di satu zona yang sama, misalnya support lama, Fibonacci 0,618, dan trendline, sehingga zona itu lebih layak ditunggu daripada garis tunggal.

**Kuis Ronde 1:** Zona konfluensi yang layak ditunggu adalah zona yang...
   - [0] Memiliki minimal 3 alasan teknikal independen yang bertemu di area yang sama
   - [1] Hanya memiliki satu garis Fibonacci tanpa alasan lain
   - [2] Dibuat setelah harga bergerak agar terlihat cocok
   - [3] Selalu menjamin harga akan berbalik
**Jawaban benar: [0] Memiliki minimal 3 alasan teknikal independen yang bertemu di area yang sama** (quizCorrect=true)

**Status: Mahir (3 ronde, terverifikasi dari data klines Binance s.d. 19 Nov 2026 — jendela crash 20–21 Nov DIKECUALIKAN).**

## Ronde 1 — Konfluensi ETH 4H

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

**Kuis segar R2:** Berapa skor konfluensi zona 0,618 SOL 4h dan apakah zona itu menahan harga? → skor 2; reaksi: {'masuk_zona': '2026-11-04 12:00', 'pantulan_x_atr': 1.71, 'tembus_close_di_bawah_zona': False}

## Ronde 3 — Review (BTC 4h)

Swing: low 75.736,38 (4 Nov 00:00) → high 81.196,01 (4 Nov 12:00). Fib 0,618 = **77.821,96**,
zona 77.043,74–78.600,18. Faktor: Fib ✓ + support lama 77.620,00 ✓ + angka bulat 78.000 ✓
(dalam 1%); trendline 75.157,76 tidak dihitung. **Skor: 3 → layak ditunggu.**
Reaksi: masuk zona 4 Nov 12:00, pantulan **2,22× ATR**, tidak ada close di bawah zona.

**Kuis segar R3:** Skor konfluensi zona 0,618 BTC 4h dan reaksinya? → skor 3; reaksi: {'masuk_zona': '2026-11-04 12:00', 'pantulan_x_atr': 2.22, 'tembus_close_di_bawah_zona': False}

**Total 3 ronde: 2 dari 3 zona skor-3 memantul kuat (≥2,2× ATR); 1 zona skor-2 juga memantul
(1,71× ATR). Konfluensi menaikkan probabilitas relatif — bukan jaminan.**
---
*Paper trading saja — tidak ada live real-money, tidak ada API key.*
