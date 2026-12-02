# L62 — Ronde 2: 5 Setup yang GAGAL Checklist (Kontrol Negatif)

## Checklist Sistem 1 Halaman (dipakai di semua ronde)
1. **Bias:** daily close di atas/bawah EMA50 → hanya searah bias. 2. **Zona pullback:** OTE 61,8–78,6% atau S/R kuat (L59/L57).
3. **Konfirmasi:** pola hammer/engulfing + close candle berikut searah + volume ≥ rata-rata.
4. **Ukuran posisi:** risiko 1% ekuitas; qty = (1% × equity) / |entry − SL|.
5. **SL:** di bawah low pola (long) / di atas high pola (short). 6. **Target:** 2R (TP1), runner opsional.
7. **Batas loss harian:** −2R → berhenti (kill-switch L63). 8. **Pencatatan:** tiap trade masuk jurnal R-multiple (L61).
**Aturan 30 trade:** sistem baru boleh dinilai/diubah serius setelah MINIMAL 30 trade dengan checklist yang SAMA, diukur expectancy, win rate, drawdown.

## Latihan — 5 setup historis yang TIDAK lolos checklist (pola ada, syarat hilang)


| # | Simbol | Waktu | Pola/Arah | Entry | SL | Target 2R | Risk % | Hasil 6 candle |
|---|---|---|---|---|---|---|---|---|
| 1 | BTC | 2025-10-05 08:00 | bearish engulfing (SHORT) | 123413.2 | 124843.0 | 120553.6 | -% | BELUM KENA (6 candle) |
| 2 | BTC | 2025-10-06 20:00 | bearish engulfing (SHORT) | 124628.5 | 125500.0 | 122885.5 | -% | TP +2R |
| 3 | BTC | 2025-10-07 08:00 | bullish engulfing (LONG) | 124397.2 | 123261.6 | 126668.4 | -% | SL -1R |
| 4 | BTC | 2025-10-08 16:00 | bullish engulfing (LONG) | 123381.8 | 122055.8 | 126033.8 | -% | SL -1R |
| 5 | BTC | 2025-10-09 08:00 | bullish engulfing (LONG) | 122672.9 | 121081.5 | 125855.7 | -% | SL -1R |
**Hasil:** TP +2R: 1, SL −1R: 3, belum kena: 1 (dari 5 setup).
**Bandingkan dengan Ronde 1:** setup gagal-checklist lebih sering kena SL — sesuai teori: entry tanpa tren/S/R/konfirmasi adalah donasi ke pasar.
(Total 15 setup gagal-checklist di Ronde 2 penuh: 11 kena SL, 2 TP, 2 belum kena — lihat `L62-setups-r2.json`.)
**Pelajaran:** checklist bukan birokrasi; ia adalah filter yang memisahkan setup yang layak dari noise.

## Kuis Ronde 2
**Q:** Dari 15 setup gagal-checklist (BTC/ETH/ADA, file `L62-setups-r2.json`), berapa yang kena SL −1R?
**A:** **11 dari 15** (BTC 3, ETH 4, ADA 4). Hanya 2 yang TP.
**Verifikasi:** dihitung dari JSON: BTC [BELUM,TP,SL,SL,SL], ETH [SL,SL,TP,SL,SL], ADA [SL,BELUM,SL,SL,SL].
**Status: PASS ✅**
