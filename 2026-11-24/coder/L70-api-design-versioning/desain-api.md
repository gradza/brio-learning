# L70 Ronde 1 — Desain API Perpustakaan v1

## Prinsip
- REST, JSON, versioning di URL: `/v1/...`
- Status: 200 OK, 201 Created, 400 Bad Request, 404 Not Found, 409 Conflict, 422 Unprocessable

## Endpoints
| Method | URL | Keterangan |
|---|---|---|
| GET | /v1/buku | Daftar buku (pagination) |
| POST | /v1/buku | Tambah buku → 201 |
| GET | /v1/buku/{id} | Satu buku |
| PUT | /v1/buku/{id} | Ganti buku penuh |
| PATCH | /v1/buku/{id} | Ubah sebagian |
| DELETE | /v1/buku/{id} | Hapus buku |
| GET | /v1/anggota | Daftar anggota |
| POST | /v1/anggota | Tambah anggota → 201 |
| GET | /v1/anggota/{id} | Satu anggota |
| POST | /v1/peminjaman | Pinjam buku → 201 (409 bila buku sedang dipinjam) |
| GET | /v1/peminjaman?anggota_id=3 | Peminjaman per anggota |
| PATCH | /v1/peminjaman/{id}/kembali | Kembalikan buku |

## Contoh JSON
GET /v1/buku/5 → 200
```json
{ "id": 5, "judul": "Laskar Pelangi", "penulis": "Andrea Hirata", "tahun": 2005, "tersedia": true }
```
POST /v1/peminjaman → 201
```json
{ "id": 12, "buku_id": 5, "anggota_id": 3, "tanggal_pinjam": "2026-11-24", "tanggal_kembali": null, "status": "dipinjam" }
```

## Pagination
GET /v1/buku?page=2&limit=10 → 200
```json
{ "data": [ ...10 buku... ], "page": 2, "limit": 10, "total": 57, "total_pages": 6 }
```

## 3 skenario
1. Anggota meminjam buku tersedia → POST /v1/peminjaman → 201, buku.tersedia=false.
2. Anggota meminjam buku yang sedang dipinjam → 409 Conflict { "error": "buku sedang dipinjam" }.
3. Cari buku halaman 2 → GET /v1/buku?page=2&limit=10 → 200 + metadata pagination.
