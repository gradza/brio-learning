# Pelajaran 54 — Checklist Konfluensi Sebelum Entry: Sistem Go / No-Go (Hari-4, 23 Nov 2026)

**Track:** Multi-Timeframe & Sistem Trading | **Level:** Lanjut | **XP:** 50

**Ringkasan materi:** Checklist konfluensi mengubah entry dari keputusan impulsif menjadi keputusan go atau no-go berdasarkan bias HTF, zona, pemicu, volume, rasio, dan risiko.

**Kuis Ronde 1:** Apa keputusan yang benar bila satu poin wajib checklist gagal terpenuhi?
   - [0] No-go: lewati setup meskipun terlihat menarik
   - [1] Tetap entry dengan ukuran lebih besar agar cepat balik modal
   - [2] Abaikan checklist karena intuisi lebih penting
   - [3] Entry tanpa stop loss karena zona sudah bagus
**Jawaban benar: [0] No-go: lewati setup meskipun terlihat menarik** (quizCorrect=true)

**Status: Mahir (3 ronde, terverifikasi dari data klines Binance s.d. 19 Nov 2026 — jendela crash 20–21 Nov DIKECUALIKAN).**

## Ronde 1 — Checklist 7 Poin pada 5 Setup Historis BTC 4H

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

**Kuis segar R2:** Setup SOL 4h yang lolos checklist 7 poin (skor >=6 dan semua poin wajib) — ada berapa? → {'L41 SOL engulfing 2026-11-18 20:00 (bullish)': 'NO-GO (zona <3 konfluensi — data L41 tidak membuktikan zona)', 'L41 SOL engulfing 2026-11-16 16:00 (bullish)': 'NO-GO (zona <3 konfluensi — data L41 tidak membuktikan zona)', 'L41 SOL engulfing 2026-11-15 04:00 (bearish)': 'NO-GO (zona <3 konfluensi — data L41 tidak membuktikan zona)', 'L45 SOL 2026-10-12 08:00 entry 111.01': 'NO-GO', 'L45 SOL 2026-10-20 04:00 entry 104.41': 'NO-GO', 'L45 SOL 2026-10-21 20:00 entry 106.97': 'NO-GO', 'L45 SOL 2026-10-29 12:00 entry 102.7': 'NO-GO'}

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

**Kuis segar R3:** Dari 5 setup R3, berapa yang GO? Apa pola kegagalan yang berulang? → {'L45 ETH 2026-10-11 20:00 entry 2536.94': 'NO-GO', 'L45 ETH 2026-10-20 16:00 entry 2437.92': 'NO-GO', 'L45 ETH 2026-10-29 12:00 entry 2369.06': 'NO-GO', 'L45 ETH 2026-10-28 16:00 entry 2371.51': 'NO-GO', 'L41 ETH 1h bearish engulfing (contoh searah tren)': 'NO-GO'}

**Total 3 ronde: 17 setup dinilai, 1 GO (5,9%).** Di rezim bearish, sistem yang
jujur memang seharusnya banyak berkata NO-GO. Setup dengan checklist sempurna tetap
bisa gagal — fungsi checklist adalah konsistensi dan evaluasi, bukan jaminan.
---
*Paper trading saja — tidak ada live real-money, tidak ada API key.*
