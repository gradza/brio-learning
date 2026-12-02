# Pelajaran 13 — HTTP dan REST API Dasar (Putaran 1)
# Latihan: panggil API jsonplaceholder dengan curl, catat status/method/isi JSON,
# lalu buat tabel 5 endpoint REST untuk aplikasi toko buku.

## 1. GET https://jsonplaceholder.typicode.com/posts/1
- Method: GET
- Status: 200 OK (terverifikasi dengan curl, lihat r1_posts-1.json)
- Isi JSON (292 bytes):
```json
{
  "userId": 1,
  "id": 1,
  "title": "sunt aut facere repellat provident occaecati excepturi optio reprehenderit",
  "body": "quia et suscipit\nsuscipit recusandae consequuntur expedita et cum\nreprehenderit molestiae ut ut quas totam\nnostrum rerum est autem sunt rem eveniet architecto"
}
```

## 2. GET https://jsonplaceholder.typicode.com/users
- Method: GET
- Status: 200 OK (terverifikasi dengan curl, lihat r1_users.json)
- Isi JSON: array 10 user (5645 bytes). User pertama:
```json
{
  "id": 1,
  "name": "Leanne Graham",
  "username": "Bret",
  "email": "[EMAIL-REDACTED]",
  "address": { "street": "Kulas Light", "suite": "Apt. 556", "city": "Gwenborough", "zipcode": "92998-3874" },
  "phone": "1-770-736-8031 x56442",
  "website": "hildegard.org",
  "company": { "name": "Romaguera-Crona" }
}
```

## 3. Tabel 5 endpoint REST untuk aplikasi toko buku

| # | Method | URL | Kegunaan |
|---|--------|-----|----------|
| 1 | GET | /buku | Mengambil daftar semua buku di toko |
| 2 | GET | /buku/:id | Mengambil detail satu buku berdasarkan ID |
| 3 | POST | /buku | Menambahkan buku baru ke katalog |
| 4 | PUT | /buku/:id | Mengubah data buku yang sudah ada |
| 5 | DELETE | /buku/:id | Menghapus buku dari katalog |

Prinsip REST yang dipakai: resource bernama kata benda jamak (/buku),
method HTTP menyatakan aksi (bukan kata kerja di URL), dan response memakai JSON.

## Kuis putaran 1
Soal: Method HTTP mana yang digunakan untuk mengambil data tanpa mengubahnya di server?
Jawaban benar: indeks 2 = GET (opsi: POST, DELETE, GET, PUT).
