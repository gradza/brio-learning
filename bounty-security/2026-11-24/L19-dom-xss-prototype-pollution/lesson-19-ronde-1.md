# Bounty-Security Day-3 — L19 — DOM-Based XSS: Source, Sink & Pengantar Prototype Pollution — Ronde 1 — 24 Nov 2026

**Status: PASS (Mahir)** — latihan dieksekusi sebagai file nyata di localhost/lab lokal, output di log yang dikutip. Substitusi dicatat jujur di bawah.

## Materi (Space)
- DOM XSS: data dari **source** (mis. `location.search`, `location.hash`) mengalir ke **sink** berbahaya (`innerHTML`, `document.write`, jQuery `.html()`) tanpa sanitasi → dieksekusi di browser korban.
- Perbaikan: `textContent` / `.text()` (teks, bukan markup), atau DOMPurify untuk HTML yang memang dibutuhkan.
- Prototype pollution: merge objek rekursif tanpa guard `__proto__`/`constructor`/`prototype` mencemari `Object.prototype` → semua objek mewarisi properti penyerang.

## Latihan Space (30 mnt) — simulasi + file HTML lab lokal
- `dom_sim.py`, output `dom-r1.log`:
  - Source `location.search` + sink `innerHTML`, payload `<img src=x onerror=alert(1)>` → tag UTUH dalam output (`<div><img src=x onerror=alert(1)></div>`) = akan dieksekusi browser → XSS TERBUKTI (model sink).
  - Sink `textContent` → `&lt;img src=x onerror=alert(1)&gt;` (ter-escape, tidak dieksekusi).
  - Merge rentan menerima `__proto__` tanpa guard (pola rentan di JS: `{}.polluted == true`); `merge_fixed` menolak `__proto__` → aman.
- File: `vuln.html` (sink `innerHTML` dari `location.hash`) dan `fixed.html` (sink `textContent`) — lab lokal, jangan dibuka dari situs nyata.

## Kuis Space (Ronde 1)
**Soal:** Pasangan source+sink penyebab DOM XSS?
**Jawaban benar:** `location.search` sebagai source dan `innerHTML` sebagai sink. ✅
**Alasan:** persis pasangan yang diuji di `dom_sim.py`.

## Substitusi (jujur)
- **PortSwigger Academy TIDAK dipakai** (butuh browser interaktif; VM ini tidak bisa) → lab lokal + model sink Python yang mereproduksi perilaku source→sink. Eksekusi `onerror` di browser NYATA tidak dijalankan; yang dibuktikan adalah tag payload lolos utuh ke sink vs ter-escape di sink aman. Ini batasan yang dicatat, bukan klaim eksekusi browser.
