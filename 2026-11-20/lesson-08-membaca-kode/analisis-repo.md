# Pelajaran 8 — Membaca Dokumentasi dan Source Code Orang Lain secara Sistematis

Repo yang dipilih: **psf/requests** — https://github.com/psf/requests
Alasan memilih: pustaka HTTP Python yang sangat populer, README jelas, contoh penggunaan langsung bisa dijalankan, dan relevan dengan Pelajaran 3 (HTTP/REST API).
Bukti: `README-requests-awal.md` berisi 120 baris pertama README asli (diambil via curl, HTTP 200).

## 1. Apa tujuan proyek ini?
Requests adalah pustaka HTTP Python yang sederhana namun elegan, untuk mengirim request HTTP/1.1 dengan sangat mudah — tanpa perlu menambahkan query string secara manual atau meng-encode data PUT/POST sendiri. Dipakai ~300 juta unduhan/minggu dan menjadi dependensi 4.000.000+ repositori (menurut README).

## 2. Apa entry point-nya?
- Entry point pengguna: `import requests`, lalu fungsi tingkat atas seperti `requests.get(...)`, `requests.post(...)` — didefinisikan di `src/requests/api.py` (`request()`, `get()`, `post()`, `put()`, `patch()`, `delete()`, `head()`, `options()`).
- Di baliknya, fungsi-fungsi itu membuat `Session` dan memanggil `Session.request()`.
- Entry point instalasi: `python -m pip install requests`, Python 3.10+.

## 3. Tiga fungsi / file terpenting
1. **`src/requests/api.py` — `request()` dan `get()/post()/...`**
   API publik yang dipakai semua orang. Menerima method + URL, membuat session sementara, meneruskan ke `Session.request()`.
2. **`src/requests/sessions.py` — `Session.request()` / `Session.send()`**
   Jantungnya: menyiapkan request, menggabungkan setting session, mengirim lewat adapter, menangani redirect, cookies, dan autentikasi.
3. **`src/requests/models.py` — `Request`, `PreparedRequest`, `Response`**
   `PreparedRequest.prepare()` mengubah method/URL/headers/body menjadi request siap kirim; `Response` menyimpan `status_code`, `headers`, `encoding`, `text`, dan `.json()`.

File pendukung penting lain: `adapters.py` (HTTPAdapter + connection pooling via urllib3), `auth.py` (Basic/Digest auth), `exceptions.py`.

## 4. Dua pertanyaan yang masih saya miliki setelah membacanya
1. Bagaimana tepatnya `Session` mengelola connection pooling dan keep-alive lewat `HTTPAdapter`/`urllib3` — kapan koneksi ditutup dan bagaimana batas pool diatur?
2. Bagaimana alur redirect dan retry bekerja bersama cookies dan autentikasi — apakah header Authorization diteruskan ke host yang berbeda saat redirect?

## Kuis
Pertanyaan: Apa langkah pertama yang paling efektif saat mempelajari sebuah codebase baru?
Jawaban benar: **Membaca README dan mencoba contoh penggunaan terlebih dahulu** (opsi 1).

## Cara saya membacanya (sesuai materi)
README dulu -> coba contoh `requests.get('https://httpbin.org/...')` -> cari entry point `api.py` -> ikuti alur ke `Session.request()` -> baca test sebagai contoh perilaku yang diharapkan.
