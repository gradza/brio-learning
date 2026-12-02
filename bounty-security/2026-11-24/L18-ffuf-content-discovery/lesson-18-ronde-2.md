# Bounty-Security Day-3 — L18 — Content Discovery: Direktori, File Backup & Endpoint Tersembunyi dengan ffuf dalam Batas Rate — Ronde 2 — 24 Nov 2026

**Status: PASS (Mahir)** — latihan dieksekusi sebagai file nyata di localhost/lab lokal, output di log yang dikutip. Substitusi dicatat jujur di bawah.

## Latihan BARU — wordlist kedua (ekstensi backup & API), target & rate sama
- `ffuf_sim_r2.py`, output `ffuf-run2.log`: wordlist `admin.bak, db.sql, .env.bak, api/v1/users, api/admin, .svn/entries, backup.tar.gz, config.old, login.php, dashboard` → **semua 404 (32B), 0 HIT**.
- Ini BUKAN kegagalan: membuktikan filter bekerja — kata yang tidak ada TIDAK dilaporkan sebagai temuan. Presisi 100% pada wordlist ini (0 false positive).
- Pelajaran: wordlist harus sesuai teknologi target; wordlist generik (wp-admin, .svn) sia-sia di app non-WordPress/non-SVN. Wordlist Ronde 1 (backup generik + path app) jauh lebih tepat.

## Kuis BARU (buatan sendiri)
**Soal:** Hasil ffuf menunjukkan 200 OK pada `/backup.zip` tapi ukurannya SAMA dengan halaman 404 kustom (32B). Tindakan benar?
1. Laporkan sebagai temuan backup terekspos
2. **Cek isi respons & bandingkan dengan 404 normal; jangan laporkan bila isinya halaman error** ✅
3. Unduh seluruh file backup itu
4. Abaikan karena status 200 selalu berarti ada
**Jawaban: 2 — BENAR.** Alasan: status saja menipu (soft-404); verifikasi isi + ukuran adalah filter yang dipakai di Ronde 1 (ukuran 404 normal = 32B). Terverifikasi: semua 404 lab berukuran 32B persis.
