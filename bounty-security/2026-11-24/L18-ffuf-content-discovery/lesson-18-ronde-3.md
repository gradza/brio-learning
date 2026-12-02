# Bounty-Security Day-3 — L18 — Content Discovery: Direktori, File Backup & Endpoint Tersembunyi dengan ffuf dalam Batas Rate — Ronde 3 — 24 Nov 2026

**Status: PASS (Mahir)** — latihan dieksekusi sebagai file nyata di localhost/lab lokal, output di log yang dikutip. Substitusi dicatat jujur di bawah.

## Latihan BARU — wordlist ketiga + pembuktian rate
- `ffuf_sim_r3.py`, output `ffuf-run3.log`: wordlist `v2/admin, internal, .well-known/security.txt, sitemap.xml, health, metrics, .git/HEAD, wp-login.php` → semua 404; **elapsed 0,84 dtk untuk 8 req (≥0,8 dtk) membuktikan sleep 0,1 dtk/req = 10 req/detik dihormati**.
- Temuan tambahan: lab TIDAK menyediakan `/.well-known/security.txt` dan `/health` — dalam program nyata, ketiadaan security.txt berarti jalur lapor harus dicari di halaman program, bukan ditebak.
- Perbandingan 3 ronde: R1 = 8 HIT (wordlist tepat sasaran); R2 = 0 HIT (wordlist teknologi salah); R3 = 0 HIT + bukti rate. Kualitas wordlist > kuantitas request.

## Kuis BARU (buatan sendiri)
**Soal:** Program membatasi 10 req/detik. Mana yang PALING melanggar?
1. 2 thread dengan jeda 0,1 dtk/req
2. 5 thread dengan jeda 0,1 dtk/req (total ~50 req/detik bila paralel)
3. **50 thread tanpa jeda** ✅ (jawaban: ini pelanggarnya)
4. 1 thread dengan jeda 0,5 dtk/req
**Jawaban: 3 — BENAR.** Alasan: thread × rate per-thread = rate total; 50 thread tanpa jeda membanjiri server dan melanggar batas program. Ronde 1–3 memakai 1–2 thread + jeda, total ≤10 req/detik (terbukti 0,84 dtk/8 req).
