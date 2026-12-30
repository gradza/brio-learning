# API Perpustakaan v1
| Metode | Endpoint | Keterangan |
|---|---|---|
| GET | /api/v1/buku?page=1&limit=20 | Daftar + meta {page,limit,total}, limit maks 50 |
| GET | /api/v1/buku/:id | Detail; 404 {error:{kode,pesan}} bila tak ada |
| POST | /api/v1/buku | Buat {judul,penulis}; 201 / 422 validasi |
| PATCH | /api/v1/buku/:id | Ubah sebagian |
| DELETE | /api/v1/buku/:id | Hapus; 204 |
Contoh respons daftar: {"data":[{"id":1,"judul":"Buku 1"}],"meta":{"page":1,"limit":20,"total":25}}
Breaking: ganti/hapus nama field, ubah tipe, wajibkan field baru. Aman: tambah field opsional/endpoint/dokumentasi.
