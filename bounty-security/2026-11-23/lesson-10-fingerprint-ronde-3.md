# L10 — Fingerprinting Teknologi (Ronde 3) — 23 Nov 2026

**Jalur:** Recon & OSINT · **Topik #2** · **Lesson ID Space: 10**
**Sudut baru ronde 3:** laporan fingerprint lengkap 3 app + skor keyakinan +
satu kasus false positive + bug lab sendiri yang ditemukan dan diperbaiki.

## Lab

File yang sama: `lab-10/fingerprint_app.py` + `lab-10/probe.py`.
Laporan akhir (`lab-10/fingerprint-report.json` + ringkasan di probe):

```
RONDE 3 keyakinan: A=PHP/Laravel TINGGI (4 sumber sepakat);
B=Python/Flask TINGGI (3 sumber vs 1 header bohong);
C=RENDAH (hanya favicon generik + tanpa header — tidak bisa disimpulkan)
```

| App | Kesimpulan | Sumber sepakat | Keyakinan |
|---|---|---|---|
| A | PHP 8.1.2 / Laravel 10.x / Apache 2.4.52 | header, cookie, favicon, 404, 500 (5) | TINGGI |
| B | Python / Flask 3.0 | cookie, favicon, 404, 500 (4) vs header bohong (1) | TINGGI (setelah triangulasi) |
| C | Tidak diketahui | favicon generik saja | RENDAH — jangan menebak |

**Kasus false positive yang sengaja dibuat:** bila hunter hanya membaca
`X-Powered-By` App B (`ASP.NET`), ia akan menyiapkan payload .NET dan
membuang waktu — padahal targetnya Python. False positive ini nyata di lab:
simulasi Wappalyzer melaporkan "ASP.NET" berdampingan dengan "Flask".
Satu sumber = satu hipotesis, bukan identifikasi.

## Bug lab sendiri: framework membocorkan dirinya

Pada run pertama, SEMUA respons membawa header tambahan
`Server: BaseHTTP/0.6 Python/3.12.3` — `BaseHTTPRequestHandler.send_response()`
menambahkan header Server default SEBELUM header lab diset. Akibatnya:
assert "header B harus mengaku nginx" GAGAL (nilai gabungan
`BaseHTTP/0.6 Python/3.12.3, nginx/1.18.0`), dan — lebih penting —
**semua tiga app sebenarnya membocorkan bahwa mereka Python stdlib**,
termasuk App A yang seharusnya "PHP" dan App C yang seharusnya "minimal".

Ini justru pelajaran fingerprinting yang hidup: framework bawaan membocorkan
identitas lewat header default. Perbaikan: override `send_response()` agar
tidak menambahkan header Server sama sekali (tercatat di
`fingerprint_app.py`). Setelah perbaikan, probe diulang penuh dan lolos
(exit 0); header yang terlihat 100% berasal dari konfigurasi lab.
Pelajaran untuk bertahan: matikan header default framework di produksi
(`Server`, `X-Powered-By`), pakai error page generik, pakai favicon khusus.

## Kuis ronde 3 (buatan sendiri, segar)

**Soal:** Aplikasi C nyaris tanpa header, favicon generik, dan error page
generik "Something went wrong". Apa kesimpulan fingerprint yang benar?
1. Aplikasi C pasti memakai framework X — tebak dari favicon generiknya
2. Tidak bisa disimpulkan; catat sebagai "tidak diketahui" dan cari sumber lain
3. Aplikasi C pasti aman karena tidak membocorkan apa-apa
4. Aplikasi C memakai teknologi yang sama dengan aplikasi A

**Jawaban saya: opsi 2** — ketiadaan bukti bukan bukti ketiadaan; menebak
dari favicon generik adalah false positive yang menunggu terjadi. Opsi 3 juga
salah: minim bocoran ≠ aman (celah bisa tetap ada, hanya tidak terlihat dari
fingerprint).

## Kejujuran & batasan

- Semua target lokal; DB hash lokal; Wappalyzer tiruan (didokumentasikan).
- Bug header stdlib ditemukan lewat assert yang gagal, diperbaiki, dan
  diregresi (probe penuh diulang, exit 0). Run pertama yang gagal tetap
  tersimpan sebagai pelajaran di file ini, bukan dihapus.
