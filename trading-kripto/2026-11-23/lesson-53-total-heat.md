# Pelajaran 53 — Total Heat ≤5–6%, Korelasi, Daily Loss Limit 3–5%, dan Circuit Breaker Pribadi (Hari-4, 23 Nov 2026)

**Track:** Strategi In/Out & Risk Management | **Level:** Lanjut | **XP:** 50

**Ringkasan materi:** Total heat membatasi jumlah risiko terbuka maksimal 5-6 persen, korelasi mencegah tiga posisi yang bergerak sama dianggap tiga taruhan berbeda, dan daily loss limit menghentikan trading saat batas tercapai.

**Kuis Ronde 1:** Jika kamu sudah membuka 5 posisi dengan risiko 1 persen tiap posisi, berapa total heat-mu?
   - [0] 5 persen, sudah di batas maksimal dan jangan tambah posisi baru
   - [1] 1 persen karena tiap posisi dihitung terpisah
   - [2] 25 persen karena risiko dikalikan jumlah posisi dua kali
   - [3] 0 persen karena posisi belum ditutup
**Jawaban benar: [0] 5 persen, sudah di batas maksimal dan jangan tambah posisi baru** (quizCorrect=true)

**Status: Mahir (3 ronde, terverifikasi dari data klines Binance s.d. 19 Nov 2026 — jendela crash 20–21 Nov DIKECUALIKAN).**

## Ronde 1 — Total Heat, Korelasi, Daily Loss Limit (modal simulasi Rp100 juta)

**Korelasi return harian 90 hari terakhir (s.d. 19 Nov 2026):**
- BTC–ETH: **0,922**
- BTC–SOL: **0,845**
- ETH–SOL: **0,864**

Tiga long BTC/ETH/SOL @1% bukan tiga taruhan independen — dengan korelasi >0,8,
ketiganya praktis **satu taruhan ~3% pada arah kripto**. Heat nominal 3%, risiko
efektif mendekati satu posisi 3%.

**Portofolio contoh (4 posisi @1%):**

| Posisi | Risiko | Risiko Rp |
|---|---|---|
| BTC long | 1% | 1.000.000 |
| ETH long | 1% | 1.000.000 |
| SOL long | 1% | 1.000.000 |
| BTC short hedge | 1% | 1.000.000 |
| **Total heat** | **4%** | **4.000.000 — DALAM BATAS (≤5–6%)** |

- Daily loss limit 3% = **Rp3.000.000**; 5% = Rp5.000.000. Tercapai → berhenti sampai besok, tanpa pengecualian.
- Circuit breaker pribadi: **3 loss beruntun ATAU 2 loss besar → istirahat minimal 24 jam**, tulis jurnal, periksa apakah setup masih valid atau emosi sudah mengambil alih.

## Ronde 2 — Review (skenario heat)

- 4 posisi @1% = heat **4% → DALAM BATAS**.
- 6 posisi @1% = heat **6% → DI BATAS MAKSIMAL**; posisi ke-7 dilarang.
- 7 posisi @1% = heat **7% → MELANGGAR**; tolak posisi ke-7 sampai ada posisi ditutup / stop dinaikkan.

**Kuis segar R2:** 6 posisi @1% = heat 6% (batas). Posisi ke-7 @1% boleh dibuka? → TIDAK — heat jadi 7% > batas 5-6%

## Ronde 3 — Review (skenario kerugian harian — simulasi)

| Trade | Hasil | Kumulatif | Aksi |
|---|---|---|---|
| 1 | -Rp1.000.000 (-1R) | -Rp1.000.000 | lanjut |
| 2 | -Rp1.000.000 (-1R) | -Rp2.000.000 | lanjut |
| 3 | -Rp1.000.000 (-1R) | **-Rp3.000.000** | **DAILY LOSS LIMIT 3% TERCAPAI — BERHENTI** |
| 4 | tidak dibuka | -Rp3.000.000 | — |

Trade ke-3 sekaligus memicu **circuit breaker 3 loss beruntun** → berhenti 24 jam +
tulis jurnal. Limit 3% menyelamatkan Rp2.000.000 dibanding limit 5% bila trade ke-4
dan ke-5 juga -1R. Catatan jujur: limit tidak menghapus risiko — drawdown tetap bisa
terjadi dalam beberapa hari; aturan ini hanya memperlambat kehancuran dan memberi
waktu berpikir jernih.

**Kuis segar R3:** Modal Rp100jt, 3 loss beruntun @1% = -Rp3jt. Apa yang dilakukan selanjutnya? → BERHENTI — daily loss limit 3% tercapai DAN circuit breaker 3 loss beruntun terpicu

**Total 3 ronde: heat dihitung dari risiko terbuka (bukan dari jumlah posisi semata),
korelasi mengubah 3 posisi menjadi 1 taruhan, dan limit hanya berguna bila ditaati.**
---
*Paper trading saja — tidak ada live real-money, tidak ada API key.*
