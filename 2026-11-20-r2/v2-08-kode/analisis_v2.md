# V2 Pelajaran 8 — Membaca Dokumentasi & Source Code (lebih sulit dari Ronde 1)

Ronde 1: baca 120 baris README, jawab tujuan/entry point/3 file.
Ronde 2: unduh file sumber asli `api.py` dan `sessions.py`, hitung definisi
fungsi, verifikasi entry point benar-benar ada, dan jalankan contoh nyata
dengan pustaka `requests` itu sendiri. Bukti mentah: `api.py`, `sessions.py`,
`bukti-fungsi.txt`, `hasil-requests-nyata.txt`.

## Repo
psf/requests — https://github.com/psf/requests

## 1. Tujuan (diverifikasi dari README + kode)
Pustaka HTTP Python yang sederhana namun elegan: kirim HTTP/1.1 tanpa query
string manual atau form-encoding manual. ~300 juta unduhan/minggu,
dependensi 4.000.000+ repo.

## 2. Entry point (diverifikasi dari kode, bukan hanya README)
- `requests.get/post/put/patch/delete/head/options` didefinisikan di
  `src/requests/api.py` — diverifikasi dengan grep `^def ` di file asli.
- Semuanya memanggil `request(method, url, **kwargs)`, yang membuat
  `Session()` sementara dan memanggil `Session.request()`.
- `Session.request()` di `src/requests/sessions.py` adalah jantungnya:
  menyiapkan `PreparedRequest`, menggabungkan setting session, mengirim
  lewat `HTTPAdapter`, menangani redirect dan cookies.

## 3. Tiga file/fungsi terpenting (dengan bukti jumlah definisi)
Lihat `bukti-fungsi.txt` untuk daftar `def` yang dihitung dari file asli.
1. `api.py` — `request()`, `get()`, `post()`, `put()`, `patch()`, `delete()`, `head()`, `options()`.
2. `sessions.py` — `Session.request()`, `Session.send()`, `Session.prepare_request()`, `Session.resolve_redirects()`.
3. `models.py` — `PreparedRequest.prepare()`, `Response.json()`, `Response.raise_for_status()` (dijelaskan dari struktur yang dibaca; fokus V2 pada api.py & sessions.py yang diunduh).

## 4. Eksperimen nyata (bukan hanya baca)
Dijalankan `requests.get('https://httpbin.org/get')` dan
`requests.get('https://jsonplaceholder.typicode.com/users/1')` — lihat
`hasil-requests-nyata.txt`. Keduanya status 200, `.json()` berhasil diparse,
dan header `Content-Type` terkonfirmasi `application/json`.

## 5. Dua pertanyaan lanjutan (lebih spesifik dari Ronde 1)
1. Di `Session.send()`, bagaimana urutan tepatnya: adapter dipilih dari
   `get_adapter()`, lalu `send()` dipanggil — apa yang terjadi pada
   `rebuild_auth` / `rebuild_proxies` saat redirect lintas host?
2. Bagaimana `HTTPAdapter` mengatur `pool_connections` dan `pool_maxsize`
   default, dan kapan koneksi benar-benar ditutup vs dipakai ulang?

## Kuis
Jawaban benar: membaca README dan mencoba contoh penggunaan terlebih dahulu.
