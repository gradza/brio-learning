# Pelajaran 43 — Order Block: Candle Terakhir Sebelum Gerakan Impulsif (Hari-4, 23 Nov 2026)

**Track:** Struktur Pasar & Smart Money | **Level:** Lanjut | **XP:** 50

**Ringkasan materi:** Order block bullish adalah candle bearish terakhir sebelum dorongan naik yang menembus struktur, dan zona body-nya sering diuji ulang sebagai area entry potensial.

**Kuis Ronde 1:** Apa itu order block bullish?
   - [0] Candle bearish terakhir sebelum gerakan naik impulsif yang menembus struktur
   - [1] Candle hijau mana pun di tengah tren naik
   - [2] Resistance lama yang sudah berkali-kali ditembus
   - [3] Gap harga yang tidak pernah terisi
**Jawaban benar: [0] Candle bearish terakhir sebelum gerakan naik impulsif yang menembus struktur** (quizCorrect=true)

**Status: Mahir (3 ronde, terverifikasi dari data klines Binance s.d. 19 Nov 2026 — jendela crash 20–21 Nov DIKECUALIKAN).**

## Ronde 1 — Order Block BTC 4H (3 gerakan impulsif dicari, 2 memenuhi syarat)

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

**Kuis segar R2:** Order block SOL 4h yang diuji ulang — berapa yang bertahan (close di atas low zona)? → [{'impuls': '2026-11-04 12:00', 'ob_candle': '2026-11-04 00:00', 'zona': [89.86, 92.99], 'retest': {'tanggal': '2026-11-05 12:00', 'bertahan': False}}]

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

**Kuis segar R3:** Order block ETH 4h — berapa yang diuji ulang dan bertahan? → [{'impuls': '2026-10-11 12:00', 'ob_candle': '2026-10-11 00:00', 'zona': [2499.24, 2513.59], 'retest': {'tanggal': '2026-10-12 16:00', 'bertahan': False}}, {'impuls': '2026-11-02 00:00', 'ob_candle': '2026-11-01 16:00', 'zona': [2254.65, 2271.77], 'retest': {'tanggal': '2026-11-02 12:00', 'bertahan': False}}, {'impuls': '2026-11-04 12:00', 'ob_candle': '2026-11-04 00:00', 'zona': [2226.44, 2281.15], 'retest': {'tanggal': '2026-11-05 12:00', 'bertahan': True}}]

**Total 3 ronde: 6 OB diuji, 5 tembus saat retest, 1 bertahan (yang berkonfluensi).**
---
*Paper trading saja — tidak ada live real-money, tidak ada API key.*
