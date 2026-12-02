# L63 — Ronde 3: Stress Test Kill-Switch + Position Sizing

## Latihan — simulasi urutan close (dihitung dengan class KillSwitch yang sama)
Urutan: −1R, +2R, −1R, −1R, −1R.
- Setelah −1R: PnL −1R → boleh lanjut. Setelah +2R: PnL +1R → boleh lanjut.
- Setelah −1R: PnL 0R → boleh lanjut. Setelah −1R: PnL −1R → boleh lanjut.
- Setelah −1R: PnL −2R → **TRIP, berhenti**.
**Verifikasi (dijalankan):** lihat `L63-killswitch-test.txt`.

## Latihan — position sizing baru
Equity $5.000, entry $60.000, SL $59.400 → risk $50 (1%), jarak $600 → qty **0,0833 BTC**.
**Verifikasi:** 5000×1% = 50; 50/600 = 0,08333.

## Kuis Ronde 3
**Q:** Equity $5.000, risiko 1%, entry $60.000, SL $59.400 — berapa ukuran posisi?
**A:** **0,0833 BTC**.
**Verifikasi:** `position_size(5000, 60000, 59400)` = 0,08333 (lihat `L63-killswitch-test.txt`).
**Status: PASS ✅**
