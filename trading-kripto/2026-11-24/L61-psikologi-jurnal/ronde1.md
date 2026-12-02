# L61 — Psikologi Trading: Revenge, FOMO, Overtrading & Jurnal R-Multiple — Ronde 1

**Data:** jurnal paper TRADING NYATA — `mk-method/paper_ledger.json` + `mk-method-mtf/paper_ledger.json`
(forward-test MK method, sinyal dari scanner, 23–24 Nov 2026; BUKAN trade diskresioner).

## Latihan — audit 20 trade terakhir (yang ada: 17 posisi, 8 closed)
### mk-method (10 posisi, 5 closed)
| Metrik | Nilai |
|---|---|
| Closed / win / loss | 5 / 3 / 2 |
| Win rate | 60% | 
| Rata-rata win / loss | +2,0R / −1,0R |
| Expectancy | **+0,8R per trade** |
| Total R | +4,0R |
| Trade | JUP-long −1R (SL), MET-short +2R (TP1), CC-long +2R, CFX-long −1R, NEAR-short +2R |
### mk-method-mtf (7 posisi, 3 closed)
| Closed / win / loss | 3 / 1 / 2 | Win rate 33,3% | Avg win +2,0R / loss −1,0R | Expectancy **−0,0R** | Total 0,0R |
### Gabungan: 8 closed, 4W/4L, win rate 50%, avg win +2,0R, avg loss −1,0R, expectancy **+0,5R**, total **+4,0R**.

## Tandai pemicu emosi (heuristik, JUJUR dicatat keterbatasannya)
- **Revenge-candidate** (sinyal 0–60 mnt setelah SL): hanya **MET-short 01:45 WIB** (sinyal 30 mnt setelah JUP SL 01:15) → hasil +2R.
  **Koreksi atas deteksi awal:** GRT-long 07:00 WIB sempat ter-flag, tapi sinyalnya SIMULTAN dengan DGAI-long 07:00 (dua sistem paralel), bukan setelah SL DGAI (close 08:00) — flag dicabut setelah verifikasi timestamp. Audit yang jujur mengoreksi flag-nya sendiri.
  **Catatan jujur:** sinyal ini dihasilkan OTOMATIS oleh cron scanner, bukan keputusan manusia pasca-loss — jadi label "revenge" di sini adalah proxy frekuensi, bukan emosi. Risiko manusianya rendah; risiko sistemnya adalah FREKUENSI: 17 posisi dalam 1 hari di 2 sistem.
- **Overtrading (frekuensi):** 24 Nov = 10 posisi (mk-method) + 7 posisi (mtf) dalam satu hari. Bukan overtrading emosional, tapi tetap butuh batas: maks posisi terbuka paralel.
- **FOMO:** tidak ada bukti FOMO diskresioner (semua entry ikut sinyal scanner + checklist).

## Aturan jeda minggu depan (1 aturan, tertulis)
**ATURAN:** setelah 2 loss beruntun (total −2R) dalam satu hari, scanner TIDAK menambah posisi baru sampai 08:00 WIB berikutnya — kill-switch harian 2R (sama seperti L63). Ditambah batas maks 6 posisi terbuka paralel di semua sistem.

## Kuis Ronde 1
**Q:** Win rate 40%, rata-rata win 2R, rata-rata loss 1R → expectancy?
**A:** 0,4×2 + 0,6×(−1) = **0,2R**.
**Verifikasi:** `0.4*2+0.6*(-1) = 0.20000000000000007` — cocok dengan jawaban Space.
**Status: PASS ✅**
