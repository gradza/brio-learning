# Bounty-Security Day-3 — L19 — DOM-Based XSS: Source, Sink & Pengantar Prototype Pollution — Ronde 2 — 24 Nov 2026

**Status: PASS (Mahir)** — latihan dieksekusi sebagai file nyata di localhost/lab lokal, output di log yang dikutip. Substitusi dicatat jujur di bawah.

## Latihan BARU — source & payload baru
- `dom_sim_r2.py`, output `dom-r2.log`: source BARU `location.hash`, sink BARU `document.write`, payload BARU `<svg onload=alert(2)>` → `<div><svg onload=alert(2)></div>` utuh = EKSEKUSI; versi aman ter-escape `&lt;svg onload=alert(2)&gt;`.
- Pollution varian 2: `constructor.prototype` juga diblokir (`safe_merge` menolak `{"constructor":{"prototype":{"x":1}}}` → True).
- Pelajaran: mengganti source/sink tidak mengubah pola — selama ada aliran source→sink berbahaya tanpa sanitasi, XSS tetap ada. `document.write` sama berbahayanya dengan `innerHTML`.

## Kuis BARU (buatan sendiri)
**Soal:** Kode `el.innerHTML = location.hash.slice(1)` diperbaiki menjadi `el.textContent = location.hash.slice(1)`. Payload `#<img src=x onerror=alert(1)>` kini…
1. Tetap dieksekusi karena source-nya sama
2. **Ditampilkan sebagai teks biasa, tidak dieksekusi** ✅
3. Dieksekusi hanya di Chrome
4. Menjadi stored XSS
**Jawaban: 2 — BENAR.** Alasan: `textContent` tidak menafsirkan markup (terbukti di Ronde 1: `&lt;img …&gt;`); source yang sama tidak berbahaya bila sink aman.
