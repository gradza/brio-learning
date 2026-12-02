# Bounty-Security Day-3 — L19 — DOM-Based XSS: Source, Sink & Pengantar Prototype Pollution — Ronde 3 — 24 Nov 2026

**Status: PASS (Mahir)** — latihan dieksekusi sebagai file nyata di localhost/lab lokal, output di log yang dikutip. Substitusi dicatat jujur di bawah.

## Latihan BARU — sink ketiga + deep merge
- `dom_sim_r3.py`, output `dom-r3.log`: sink ketiga jQuery-like `.html()` vs `.text()`, payload ketiga `<details open ontoggle=alert(3)>x</details>` → `.html()` utuh (EKSEKUSI), `.text()` ter-escape aman.
- Pollution R3: deep merge 3 level `{"a":{"b":{"__proto__":{"p":1}}}}` dengan guard di TIAP level → `__proto__` tidak masuk di level mana pun. Guard hanya di level atas TIDAK cukup — penyerang menyembunyikan kunci di level dalam.

## Kuis BARU (buatan sendiri)
**Soal:** Mengapa guard prototype pollution harus di setiap level merge rekursif?
1. Karena `__proto__` hanya berbahaya di level atas
2. **Karena kunci berbahaya bisa disembunyikan di objek bersarang; guard level atas saja akan dilewati** ✅
3. Karena JSON.parse selalu mencemari prototype
4. Karena `Object.assign` tidak bisa dipakai
**Jawaban: 2 — BENAR.** Alasan: terbukti di `dom_sim_r3.py` — `__proto__` di `a.b` lolos bila guard hanya di level 0; guard rekursif menolaknya.
