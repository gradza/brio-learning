# L62 — Sistem Trading Utuh + Aturan 30 Trade — Ronde 1

## Checklist Sistem 1 Halaman (dipakai di semua ronde)
1. **Bias:** daily close di atas/bawah EMA50 → hanya searah bias. 2. **Zona pullback:** OTE 61,8–78,6% atau S/R kuat (L59/L57).
3. **Konfirmasi:** pola hammer/engulfing + close candle berikut searah + volume ≥ rata-rata.
4. **Ukuran posisi:** risiko 1% ekuitas; qty = (1% × equity) / |entry − SL|.
5. **SL:** di bawah low pola (long) / di atas high pola (short). 6. **Target:** 2R (TP1), runner opsional.
7. **Batas loss harian:** −2R → berhenti (kill-switch L63). 8. **Pencatatan:** tiap trade masuk jurnal R-multiple (L61).
**Aturan 30 trade:** sistem baru boleh dinilai/diubah serius setelah MINIMAL 30 trade dengan checklist yang SAMA, diukur expectancy, win rate, drawdown.

## Latihan — 5 setup historis LOLOS checklist (BTC/ETH/SOL 4H, Okt/Sep/Agu 2025)


| # | Simbol | Waktu | Pola/Arah | Entry | SL | Target 2R | Risk % | Hasil 6 candle |
|---|---|---|---|---|---|---|---|---|
| 1 | BTC | 2025-10-07 16:00 | hammer/inverted-ish (bearish close) (SHORT) | 121593.6 | 122049.7 | 120681.4 | 0.38% | SL -1R |
| 2 | BTC | 2025-10-09 12:00 | bearish engulfing (SHORT) | 121079.4 | 123740.1 | 115758.0 | 2.2% | BELUM KENA (6 candle) |
| 3 | ETH | 2025-09-06 04:00 | hammer/inverted-ish (bearish close) (SHORT) | 4310.35 | 4318.36 | 4294.33 | 0.19% | TP +2R |
| 4 | ETH | 2025-09-10 00:00 | hammer (bullish) (LONG) | 4318.84 | 4283.0 | 4390.52 | 0.83% | TP +2R |
| 5 | SOL | 2025-08-07 16:00 | hammer (bullish) (LONG) | 171.66 | 166.93 | 181.12 | 2.76% | BELUM KENA (6 candle) |
**Hasil:** TP +2R: 2, SL −1R: 1, belum kena dalam 6 candle: 2 (dari 5 setup).
**Catatan metodologi (JUJUR):** SL di low/high candle pola = SL ketat → target 2R dekat dan mudah tercapai. Ini menggelembungkan win rate; SL struktural (di bawah swing low) lebih lebar dan lebih realistis. Hasil di atas BUKAN bukti sistem profitabel — baru 5 setup, butuh 30 trade.
**Rencana 30 trade paper berikutnya:** jalankan checklist ini pada forward-test MK method (cron sudah jalan) + catat tiap trade di jurnal; evaluasi setelah 30 closed trade.

## Kuis Ronde 1
**Q:** Sistem boleh dinilai/diubah serius setelah?
**A:** Minimal **30 trade** dengan checklist yang sama, diukur expectancy, win rate, drawdown.
**Verifikasi:** jawaban Space; 5 setup di atas saja tidak cukup (sampel terlalu kecil).
**Status: PASS ✅**
