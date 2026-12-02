# Pelajaran 3 — HTTP dan REST API Dasar: Catatan Praktik

Sumber data: https://jsonplaceholder.typicode.com (API publik untuk latihan)
Bukti mentah: `curl-users-1.txt`, `curl-posts-1.txt`, `hasil-api.txt`
Skrip: `fetch_api.py` (urllib, tanpa dependensi eksternal)

## Hasil

### GET /users — status 200
- Jenis: list, jumlah item: 10
- Kunci item pertama: address, company, email, id, name, phone, username, website
- Item pertama: id 1, Leanne Graham, username Bret, email [EMAIL-REDACTED]

### GET /users/1 — status 200
- Jenis: object
- Kunci: address, company, email, id, name, phone, username, website
- `address`: street Kulas Light, suite Apt. 556, city Gwenborough, zipcode 92998-3874, geo lat -37.3159 / lng 81.1496
- `company`: Romaguera-Crona, catchPhrase "Multi-layered client-server neural-net"
- Phone: 1-770-736-8031 x56442, website: hildegard.org

### GET /posts/1 — status 200
- Jenis: object
- Kunci: body, id, title, userId
- userId: 1, id: 1, title: "sunt aut facere repellat provident occaecati excepturi optio reprehenderit"
- body diawali: "quia et suscipit suscipit recusandae consequuntur expedita..."

## Perbandingan curl vs browser
- `curl` di terminal dan hasil Python `urllib` sama persis dengan yang akan terlihat di browser: JSON yang sama, status 200, Content-Type `application/json; charset=utf-8`.
- Perbedaan: browser menampilkan JSON dengan format rapi, curl menampilkan mentah; keduanya mengembalikan data yang sama.

## Metode HTTP (dari materi)
- GET = mengambil data, POST = membuat data baru, PUT/PATCH = mengubah data, DELETE = menghapus data.
- Status: 200 berhasil, 201 data berhasil dibuat, 404 tidak ditemukan, 500 kesalahan server.

## Kuis
Pertanyaan: Metode HTTP apa yang digunakan untuk mengambil data dari server?
Jawaban benar: **GET** (opsi 2).
