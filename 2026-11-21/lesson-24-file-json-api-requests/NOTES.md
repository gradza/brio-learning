# L24 — File, JSON, dan API dengan requests: Membaca Data dan Mengambil Data dari Internet

- Track: Python & Data · Level: Pemula · XP: 50

## Ringkasan materi

1. **Buka file dengan `with`.** File tertutup otomatis setelah selesai — aman dari kebocoran sumber daya. Mode `r` baca, `w` tulis baru, `a` tambah di akhir; pakai `encoding="utf-8"` agar karakter Indonesia tidak rusak.
2. **JSON = jembatan Python ↔ teks.** `json.dump` menyimpan dict/list Python ke file, `json.load` membaca file JSON kembali menjadi dict/list; struktur bersarang diakses seperti dict biasa (`data["address"]["city"]`) — tapi periksa dulu kuncinya ada.
3. **`requests.get` + status code.** `requests.get(url, timeout=10)` mengirim GET; `respons.status_code` 200 = berhasil, 404 = tidak ditemukan, 500 = masalah server; `respons.json()` mengubah isi menjadi dict Python.
4. **Jangan percaya API selalu berhasil.** Pasang `timeout` agar tidak menunggu selamanya, cek status code, dan tangani error (`Timeout`, `ConnectionError`) dengan try-except — program tetap jalan dengan pesan jelas saat jaringan bermasalah.
5. **Simpan data yang sudah diambil.** Menyimpan ke `pengguna.json` memungkinkan data diproses ulang tanpa memanggil API berulang kali (hemat kuota dan batas request).

## Latihan

File: `pengguna_api.py` (menghasilkan `pengguna.json`)
Perintah: `cd lesson-24-file-json-api-requests && python3 pengguna_api.py`

Catatan: library `requests` **sudah terpasang** di VM (versi 2.31.0, dicek dengan `python3 -c "import requests"`), jadi tidak perlu install atau fallback ke `urllib`.

Isi latihan: GET ke `https://jsonplaceholder.typicode.com/users` dengan `timeout=10`, cek `status_code == 200`, ambil 5 pengguna pertama, simpan ke `pengguna.json` (`json.dump`, indent 2), baca kembali (`json.load`) dan cetak nama + email rapi. Error handling: `Timeout`, `ConnectionError`, `RequestException` umum, dan status code bukan 200 — semuanya mencetak pesan error dan mengembalikan `None` tanpa crash.

Output verifikasi (exit 0):

```
Status code: 200
Disimpan 5 pengguna ke pengguna.json
--- Daftar pengguna (dari pengguna.json) ---
1. Leanne Graham — [EMAIL-REDACTED]
2. Ervin Howell — [EMAIL-REDACTED]
3. Clementine Bauch — [EMAIL-REDACTED]
4. Patricia Lebsack — [EMAIL-REDACTED]
5. Chelsey Dietrich — [EMAIL-REDACTED]
```

Verifikasi tambahan: `pengguna.json` berisi 5 object; user pertama punya kunci `address, company, email, id, name, phone, username, website`; nama ke-5 = Chelsey Dietrich. Semua sesuai data API.

## Kuis

**Soal:** Fungsi requests yang tepat untuk mengambil data dari sebuah API dengan method GET adalah:

**Pilihan:**
0. `requests.get()`
1. `requests.save()`
2. `requests.open()`
3. `requests.read()`

**Jawaban saya: indeks 0.**

**Penalaran:** Method HTTP GET di library `requests` dipanggil dengan `requests.get(url)` — persis seperti di `codeExample` pelajaran ini (`requests.get("https://jsonplaceholder.typicode.com/users/1", timeout=10)`). Pilihan 1–3 bukan fungsi `requests`: `save`/`open`/`read` tidak ada untuk mengambil data HTTP (menyimpan dilakukan `json.dump`, membuka file dilakukan `open()` bawaan Python). Cross-check dengan `quizAnswer` di JSON: 0 — cocok.

## Putaran 2 (reviewId 44)

File: `review2_analisis_tugas.py` (menghasilkan `tugas_belum_selesai.json`)
Perintah: `cd lesson-24-file-json-api-requests && python3 review2_analisis_tugas.py`

Isi latihan: GET ke `https://jsonplaceholder.typicode.com/todos?_limit=30` dengan `timeout=10`, dibungkus `try/except requests.exceptions.RequestException`; cek `status_code == 200`, jika bukan 200 cetak pesan error dan berhenti tanpa membuat file kosong. Jika berhasil, saring hanya `completed is False`, urutkan berdasarkan `userId` lalu `id`, simpan ke `tugas_belum_selesai.json` (`json.dump`, indent 2, `ensure_ascii=False`), lalu baca kembali dengan `with open()` + `json.load()` dalam `try/except FileNotFoundError` dan cetak ringkasan: total tugas belum selesai, jumlah per `userId`, dan 5 tugas pertama dalam format `[ ] (User 3) - Judul tugas`.

Output verifikasi (exit 0):

```
Disimpan 14 tugas belum selesai ke tugas_belum_selesai.json
--- Ringkasan Tugas Belum Selesai ---
Jumlah total tugas belum selesai: 14
Jumlah tugas per userId:
  User 1: 9 tugas
  User 2: 5 tugas
5 tugas pertama:
[ ] (User 1) - delectus aut autem
[ ] (User 1) - quis ut nam facilis et officia qui
[ ] (User 1) - fugiat veniam minus
[ ] (User 1) - laboriosam mollitia et enim quasi adipisci quia provident illum
[ ] (User 1) - qui ullam ratione quibusdam voluptatem quia omnis
```

Verifikasi tambahan pada `tugas_belum_selesai.json`: 14 item, semuanya `completed is False`, terurut berdasarkan `(userId, id)` — id pertama (1, 1), terakhir (2, 29) — dan tiap item punya kunci `completed, id, title, userId`. Jumlah per user (9 + 5 = 14) cocok dengan total.

### Kuis Putaran 2

**Soal:** Mengapa kita perlu memeriksa response.status_code (misalnya == 200) sebelum memanggil response.json() saat mengambil data dari API?

**Pilihan:**
0. Karena status 200 menandakan permintaan berhasil dan respons kemungkinan berisi JSON yang valid, sedangkan status error seperti 404 atau 500 sering berisi pesan error atau HTML yang akan membuat response.json() gagal
1. Karena status_code hanya berfungsi untuk mempercepat kecepatan unduhan data dari internet
2. Karena tanpa memeriksa status_code, requests tidak akan bisa terhubung ke API sama sekali
3. Karena status_code menentukan nama file tempat data JSON akan disimpan

**Jawaban saya: indeks 0.**

**Penalaran:** `requests.get()` berhasil di level HTTP bukan berarti berhasil di level aplikasi — server bisa menjawab 404/500 dengan isi berupa halaman error HTML atau pesan teks, dan `response.json()` akan melempar error saat mencoba mem-parsing isi itu sebagai JSON. Cek `status_code == 200` dulu memastikan kita hanya mem-parsing respons yang memang berisi data yang diminta; kalau bukan 200, program bisa berhenti dengan pesan error yang jelas (seperti yang dilakukan latihan ini) alih-alih crash di `json()` atau, lebih buruk, menyimpan data error sebagai file hasil. Pilihan 1 salah (status_code tidak memengaruhi kecepatan), pilihan 2 salah (koneksi terjadi di `get()`, terlepas dari status), pilihan 3 salah (nama file ditentukan kode kita sendiri, bukan status).

## Putaran 3 (reviewId 51)

File: `review3_laporan_api.py` (menghasilkan `todo_selesai.json`)
Perintah: `cd lesson-24-file-json-api-requests && python3 review3_laporan_api.py`

Isi latihan: GET ke `https://jsonplaceholder.typicode.com/todos?_limit=30` dengan `timeout=10`, dibungkus `try/except requests.exceptions.RequestException` (Timeout dan ConnectionError dipisah dengan pesan masing-masing); cek `status_code == 200` — jika bukan 200 cetak pesan error dan berhenti tanpa membuat file; `response.json()` juga dibungkus `try/except ValueError` untuk respons yang bukan JSON valid. Jika berhasil, filter hanya `completed is True`, transformasi tiap item menjadi dict baru berisi hanya `id`, `userId`, dan `title` dalam huruf kapital, simpan ke `todo_selesai.json` (`json.dump`, indent 2, `ensure_ascii=False`), lalu baca kembali dengan `with open()` + `json.load()` dalam `try/except FileNotFoundError` dan `json.JSONDecodeError`, dan cetak laporan dari data yang dibaca kembali (bukan dari data mentah API): total todo selesai, jumlah per `userId`, dan 3 judul pertama.

Output verifikasi (exit 0):

```
Disimpan 16 todo selesai ke todo_selesai.json
--- Laporan Todo Selesai ---
Total todo selesai: 16
Jumlah todo selesai per userId:
  User 1: 11 todo selesai
  User 2: 5 todo selesai
3 judul pertama:
  - ET PORRO TEMPORA
  - QUO ADIPISCI ENIM QUAM UT AB
  - ILLO EST RATIONE DOLOREMQUE QUIA MAIORES AUT
```

Verifikasi tambahan pada `todo_selesai.json` (dibaca ulang secara independen): 16 item, semuanya punya tepat kunci `id, userId, title` (tidak ada kunci `completed` — benar-benar data terfilter dan tertransformasi), semua judul huruf kapital, id pertama 4 dan terakhir 30, dan jumlah per user dari file (User 1: 11, User 2: 5) cocok dengan total 16 — laporan dihitung dari file yang dibaca kembali, sesuai kriteria.

### Kuis Putaran 3

**Soal:** Program kamu berhasil terhubung ke API (status code 200), tetapi response.json() tiba-tiba menimbulkan error. Apa penyebab paling mungkin dan penanganan paling tepat?

**Pilihan:**
0. API mengembalikan data yang bukan JSON valid (misalnya halaman error HTML), jadi periksa status_code dan bungkus response.json() dalam try/except sebelum memproses datanya
1. Koneksi internet pasti terputus, jadi ulangi requests.get() tanpa batas sampai berhasil
2. File JSON lokal pasti rusak, jadi hapus semua file .json di folder proyek
3. requests.get() salah digunakan, jadi ganti dengan requests.post() untuk semua pengambilan data

**Jawaban saya: indeks 0.**

**Penalaran:** Status code 200 hanya berarti server menjawab "OK" di level HTTP — isi bodinya belum tentu JSON. Server/proxy bisa mengembalikan halaman error HTML (misalnya halaman maintenance atau error gateway) dengan status 200, dan `response.json()` melempar `ValueError`/`JSONDecodeError` saat gagal mem-parsingnya. Penanganan yang tepat adalah membungkus `response.json()` dalam `try/except` (seperti yang dilakukan latihan Putaran 3 ini) dan berhenti dengan pesan error yang jelas, bukan menganggap koneksi putus. Pilihan 1 salah (koneksi sudah berhasil — buktinya respons diterima — dan retry tanpa batas berisiko loop tak berujung), pilihan 2 salah (file lokal tidak ada hubungannya dengan error parsing respons API, dan menghapus file adalah tindakan merusak), pilihan 3 salah (POST dipakai untuk mengirim data, bukan mengambil; GET sudah benar untuk membaca data).
