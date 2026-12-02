# L10 — Fingerprinting Teknologi (Ronde 2) — 23 Nov 2026

**Jalur:** Recon & OSINT · **Topik #2** · **Lesson ID Space: 10**
**Sudut baru ronde 2:** triangulasi — header bisa berbohong, jadi buktikan
teknologi dari sumber yang TIDAK bisa diklaim sepihak: cookie, favicon hash,
dan error page. App B di lab ini sengaja dikonfigurasi berbohong.

## Lab

File yang sama: `lab-10/fingerprint_app.py` + `lab-10/probe.py`
(assert triangulasi di akhir probe).

Bukti atas App B (18091), dari `lab-10/probe-output.txt`:

| Sumber | Yang dikatakan | Arah |
|---|---|---|
| Header `Server` | `nginx/1.18.0` | nginx |
| Header `X-Powered-By` | `ASP.NET` | .NET |
| Cookie `Set-Cookie` | `session=py-xyz` | Python |
| Favicon hash mmh3 `968354706` | cocok `python-app` (sha256 `3aceedf350fa50e8`) | Python |
| Error 404 | `Flask 3.0 - The requested URL was not found...` | Python/Flask |
| Error 500 | `Traceback ... File "/srv/app/main.py", line 17` | Python |

Verifikasi otomatis di `probe.py` (semua assert lolos, exit 0):

```
RONDE 2 TERBUKTI: header App B berbohong (nginx/ASP.NET);
cookie+favicon+error page = Python/Flask
```

## Temuan

- **Skor 1 vs 3:** satu header yang mengaku teknologi lain kalah oleh tiga
  sumber independen yang sepakat. Header adalah klaim termurah untuk dipalsukan
  (satu baris konfigurasi); traceback dan cookie jauh lebih mahal untuk
  dipalsukan secara konsisten.
- **Simulasi Wappalyzer ikut tertipu sebagian:** ia melaporkan nginx + ASP.NET
  (dari header) SEKALIGUS Python/Flask (dari cookie + error page) — daftar
  teknologi yang saling bertentangan. Pelajaran materi terbukti: hasil
  otomatis harus dikonfirmasi manual; detektor yang hanya membaca header akan
  salah total di kasus ini.
- **Aturan praktis yang saya pakai mulai ronde ini:** teknologi dinyatakan
  "teridentifikasi" hanya bila ≥2 sumber independen sepakat; bila sumber
  bertentangan, laporkan konfliknya, jangan pilih yang paling mudah.

## Kuis ronde 2 (buatan sendiri, segar)

**Soal:** Sebuah server mengaku `nginx` + `ASP.NET` di header, tetapi cookienya
`session=...`, error page menampilkan traceback Python, dan hash faviconnya
cocok dengan produk Python. Kesimpulan yang benar?
1. Server itu ASP.NET — header adalah sumber paling tepercaya
2. Server itu Python — tiga sumber independen mengalahkan satu header
3. Server itu nginx — Server header tidak pernah salah
4. Tidak ada kesimpulan — semua sumber sama-sama tidak tepercaya

**Jawaban saya: opsi 2** — triangulasi: cookie + favicon + error page adalah
tiga sumber independen yang sepakat, sementara header hanya satu klaim yang
murah dipalsukan. Terbukti di lab (App B).

## Kejujuran & batasan

- App B sengaja dikonfigurasi berbohong oleh saya sendiri (lab lokal) — ini
  BUKAN temuan atas server nyata.
- DB hash favicon adalah lokal (favicon buatan sendiri), bukan Shodan.
