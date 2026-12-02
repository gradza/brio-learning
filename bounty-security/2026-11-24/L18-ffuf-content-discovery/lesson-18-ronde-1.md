# Bounty-Security Day-3 — L18 — Content Discovery: Direktori, File Backup & Endpoint Tersembunyi dengan ffuf dalam Batas Rate — Ronde 1 — 24 Nov 2026

**Status: PASS (Mahir)** — latihan dieksekusi sebagai file nyata di localhost/lab lokal, output di log yang dikutip. Substitusi dicatat jujur di bawah.

## Materi (Space)
- Content discovery = enumerasi path tersembunyi (direktori, backup, .git, endpoint lama) dengan wordlist; ffuf = fuzzer cepat.
- Aturan: HANYA target in-scope yang mengizinkan; rate sesuai program (di sini 10 req/detik, maks 5 thread — dipakai 2 thread); filter 404 (status + ukuran respons 404 normal) agar tidak banjir false positive; jangan scan situs nyata.

## Latihan Space (30 mnt) — lab lokal `app.py` (127.0.0.1:8891, LabShop fiktif)
- `ffuf_sim.py` (simulasi ffuf: sleep 0,1 dtk/req = 10 req/detik, 2 thread, filter 404 + ukuran 404 normal 32B). Output `ffuf-run1.log`:
  - HIT (8): `admin` 200/20B, `admin/login` 200/5B, `.git/config` 200/11B, `backup.zip` 200/14B, `robots.txt` 200/30B, `api/users` 200/2B, `config.php.bak` 200/12B, `old.php` 200/3B
  - Terfilter (404, 32B): `wp-admin`, `.env`, `hidden`, `test`, `debug`, `secret`
- 3 jalur paling menarik: (1) `.git/config` — bisa membocorkan remote repo & riwayat; (2) `backup.zip` / `config.php.bak` — kredensial & source lama; (3) `admin/login` — permukaan auth.
- `curl -I` membuktikan header `Server: LabShop/1.0` (setelah perbaikan, lihat "Koreksi").

## Kuis Space (Ronde 1)
**Soal:** Praktik rate paling tepat saat content discovery?
**Jawaban benar:** "Mengikuti batas rate program, memakai thread rendah, serta memfilter respons agar tidak membanjiri server." ✅
**Alasan:** sesuai run: 10 req/detik, 2 thread, filter 404 — server lab tidak kebanjiran.

## Substitusi & koreksi (jujur)
- **ffuf TIDAK terinstal** (`which ffuf` kosong) → disimulasikan dengan Python (`urllib`, sleep rate-limit, thread). Bukan ffuf asli; perilaku (rate, filter, wordlist) direproduksi.
- **Juice Shop/DVWA TIDAK dipakai** (Docker tidak terinstal) → aplikasi rentan lokal buatan sendiri (`app.py`).
- **Koreksi 1:** draf pertama lab membocorkan header default `Server: BaseHTTP/0.6 Python/3.12.3` (override `send_response` menambah header kedua, bukan mengganti). Diperbaiki dengan `server_version="LabShop/1.0"`, `sys_version=""`; `curl -I` membuktikan `Server: LabShop/1.0`.
- **Koreksi 2:** percobaan rerun sempat gagal bind port 8891 (TIME_WAIT, `Address already in use`) walau `ss` tidak menunjukkan listener. Diatasi dengan `allow_reuse_address=True` + jeda 6 detik; rerun penuh PASS (`ffuf-run1.log` final).
