# L10 — Fingerprinting Teknologi (Ronde 1) — 23 Nov 2026

**Jalur:** Recon & OSINT · **Topik #2** · **Lesson ID Space: 10**
**Materi Space:** fingerprinting dari header HTTP (`Server`, `X-Powered-By`,
`Set-Cookie`), favicon hash (MurmurHash3 → Shodan `favicon.hash`), Wappalyzer,
dan error page (404/500/debug). Semua pasif dan hemat request, hanya di aset
in-scope atau lab lokal. Header bisa dipalsukan — hasil adalah hipotesis,
bukan kepastian.

## Lab: 3 aplikasi lokal, 1 probe

File: `lab-10/fingerprint_app.py` (server, port 18090–18092) +
`lab-10/probe.py` (probe + detektor simulasi Wappalyzer + lookup hash).
Favicon di-hash dengan **mmh3 (MurmurHash3)** lalu dicocokkan ke DB lokal
kecil — ini SIMULASI lookup Shodan, bukan query Shodan asli (tidak ada API
key, tidak ada request ke Shodan). Wappalyzer asli butuh browser/ekstensi —
dipakai aturan tiruan berbasis pola header/cookie/body, dicatat jujur.

Hasil (`lab-10/probe-output.txt` + `fingerprint-report.json`):

**App A (18090) — jujur:**
- Header: `Server: Apache/2.4.52 (Ubuntu)`, `X-Powered-By: PHP/8.1.2`,
  `Set-Cookie: PHPSESSID=abc123`
- Favicon hash mmh3: `-1881893429` → cocok `php-app` (sha256 `a74350248b633e1f`)
- Error 404: `Laravel 10.x - route [GET /tidak-ada] not defined.`
- Error 500: `PHP Fatal error ... /var/www/html/app/Controllers/Home.php:42`
  + stack trace `vendor/laravel/framework/.../Router.php`
- Simulasi Wappalyzer: Apache, PHP, PHP (cookie), Laravel (error page) —
  **4 sumber sepakat** → keyakinan TINGGI: PHP/Laravel di Apache.

**App B (18091) — menipu (lihat ronde 2):** header mengaku
`nginx/1.18.0` + `ASP.NET`, tapi favicon `968354706` → `python-app`,
error 404 menyebut Flask 3.0, error 500 menampilkan traceback Python
(`File "/srv/app/main.py"`).

**App C (18092) — minimal (kontrol):** tanpa `Server`/`X-Powered-By`,
favicon generik (`-1054809893`), error page generik "Something went wrong",
simulasi Wappalyzer kosong → **tidak bisa disimpulkan**.

## Temuan

- Error page adalah sumber paling bocor: 404 Laravel menyebut versi
  framework + pola route; 500 PHP membocorkan path absolut server
  (`/var/www/html/...`) dan struktur vendor.
- Favicon hash bekerja sebagai sidik jari bahkan saat header dibersihkan —
  selama favicon-nya bawaan produk (di lab ini favicon dibuat sendiri dan
  DB-nya lokal; di dunia nyata hash dicari di Shodan).
- Satu sumber tidak cukup: header adalah klaim yang bisa ditulis siapa saja;
  bukti kuat lahir dari 2+ sumber yang sepakat (ronde 2 membuktikannya).

## Kuis Space (ronde 1)

**Soal:** Apa kegunaan utama favicon hash dalam fingerprinting teknologi?
**Jawaban saya: opsi 2 (indeks 1)** — "Mengidentifikasi teknologi atau
aplikasi dari hash favicon yang dapat dicari di Shodan". Cocok dengan kunci
Space (quizAnswer=1). Opsi lain salah (menghapus/mempercepat/mengenkripsi
favicon bukan fungsinya).

## Kejujuran & batasan

- **Substitusi jujur:** Wappalyzer asli tidak dipakai (butuh browser) —
  dipakai aturan tiruan yang didokumentasikan; lookup Shodan diganti DB hash
  lokal (favicon buatan sendiri). Tidak ada klaim memakai tool aslinya.
- Semua target adalah aplikasi lokal milik sendiri (127.0.0.1); tidak ada
  fingerprinting terhadap situs nyata.
- **Bug lab sendiri (dicatat, lihat ronde 3):** run pertama membocorkan header
  `Server: BaseHTTP/0.6 Python/3.12.3` dari stdlib sebelum header lab diset —
  framework membocorkan identitasnya sendiri. Diperbaiki dengan override
  `send_response()`; probe diulang dan lolos (exit 0).
