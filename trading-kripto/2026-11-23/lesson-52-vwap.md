# Pelajaran 52 — VWAP: Patokan Harga Institusi Intraday (Hari-4, 23 Nov 2026)

**Track:** Indikator & Volume | **Level:** Lanjut | **XP:** 50

**Ringkasan materi:** VWAP adalah harga rata-rata tertimbang volume yang direset harian, dan harga di atas VWAP cenderung bias long intraday sementara harga di bawahnya cenderung bias short intraday.

**Kuis Ronde 1:** Jika harga intraday berada jauh di bawah VWAP, apa bias intraday menurut VWAP?
   - [0] Bias cenderung short dan long agresif sebaiknya dihindari sampai harga reclaim VWAP
   - [1] Bias pasti long karena harga sudah murah
   - [2] VWAP tidak relevan sama sekali untuk intraday
   - [3] Harga pasti langsung kembali ke VWAP tanpa risiko
**Jawaban benar: [0] Bias cenderung short dan long agresif sebaiknya dihindari sampai harga reclaim VWAP** (quizCorrect=true)

**Status: Mahir (3 ronde, terverifikasi dari data klines Binance s.d. 19 Nov 2026 — jendela crash 20–21 Nov DIKECUALIKAN).**

## Ronde 1 — VWAP BTC 15m (reset harian UTC, 17–19 Nov 2026)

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

**Kuis segar R2:** Di hari terakhir data SOL 15m, apakah harga ditutup di atas atau di bawah VWAP, dan berapa kejadian tembus yang bertahan 3 candle? → {'2026-11-17': {'vwap_akhir': 72.94, 'harga_akhir': 75.19, 'di_atas_vwap_akhir': True, 'kejadian': [{'waktu': '2026-11-17 00:30', 'arah': 'turun menembus VWAP', 'bertahan_3c': False, 'jarak_maks_pct': 0.29}, {'waktu': '2026-11-17 01:00', 'arah': 'naik menembus VWAP', 'bertahan_3c': True, 'jarak_maks_pct': 0.39}, {'waktu': '2026-11-17 02:00', 'arah': 'turun menembus VWAP', 'bertahan_3c': False, 'jarak_maks_pct': 0.13}]}, '2026-11-18': {'vwap_akhir': 74.06, 'harga_akhir': 73.64, 'di_atas_vwap_akhir': False, 'kejadian': [{'waktu': '2026-11-18 00:15', 'arah': 'naik menembus VWAP', 'bertahan_3c': False, 'jarak_maks_pct': 0.36}, {'waktu': '2026-11-18 00:45', 'arah': 'turun menembus VWAP', 'bertahan_3c': True, 'jarak_maks_pct': 0.65}, {'waktu': '2026-11-18 02:15', 'arah': 'naik menembus VWAP', 'bertahan_3c': False, 'jarak_maks_pct': 0.41}]}, '2026-11-19': {'vwap_akhir': 73.96, 'harga_akhir': 73.15, 'di_atas_vwap_akhir': False, 'kejadian': [{'waktu': '2026-11-19 01:15', 'arah': 'turun menembus VWAP', 'bertahan_3c': False, 'jarak_maks_pct': 0.12}, {'waktu': '2026-11-19 01:45', 'arah': 'naik menembus VWAP', 'bertahan_3c': False, 'jarak_maks_pct': 0.35}, {'waktu': '2026-11-19 02:15', 'arah': 'turun menembus VWAP', 'bertahan_3c': True, 'jarak_maks_pct': 0.59}]}}

## Ronde 3 — Review (ETH 15m)

| Hari | VWAP akhir | Harga akhir | Posisi |
|---|---|---|---|
| 17 Nov | 1.806,58 | 1.824,88 | di atas |
| 18 Nov | 1.781,24 | 1.777,19 | di bawah |
| 19 Nov | 1.782,53 | 1.757,32 | di bawah |

19 Nov: harga di bawah VWAP, tembus naik 00:15 bertahan 3 candle tapi jarak maks
hanya 0,41% — reclaim yang tidak berlanjut. Tiga aset, tiga hari: **tidak satu pun
hari di mana tembus VWAP memberi jarak >0,7%**.

**Kuis segar R3:** ETH 15m 19 Nov: harga di bawah VWAP seharian — apa bias intraday dan apa yang ditunggu? → {'vwap_akhir': 1782.53, 'harga_akhir': 1757.32, 'di_atas_vwap_akhir': False, 'kejadian': [{'waktu': '2026-11-19 00:15', 'arah': 'naik menembus VWAP', 'bertahan_3c': True, 'jarak_maks_pct': 0.41}, {'waktu': '2026-11-19 01:15', 'arah': 'turun menembus VWAP', 'bertahan_3c': False, 'jarak_maks_pct': 0.04}, {'waktu': '2026-11-19 01:45', 'arah': 'naik menembus VWAP', 'bertahan_3c': False, 'jarak_maks_pct': 0.45}]}

**Total 3 ronde: VWAP = patokan harga wajar intraday & filter bias — bukan sinyal
entry. Di kripto 24/7, definisi sesi (reset 00:00 UTC) dan VWAP antar exchange
bisa berbeda; jangan pakai sebagai sinyal mandiri.**
---
*Paper trading saja — tidak ada live real-money, tidak ada API key.*
