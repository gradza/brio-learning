# Catatan 517 — OWASP API Security (3 endpoint contoh)

Aktor selalu diambil dari token/sesi terautentikasi, tidak pernah dari
parameter request. Otorisasi dicek **per objek** di handler (anti
BOLA/IDOR — risiko nomor satu OWASP API Security Top 10).

| Endpoint | Siapa boleh akses | Validasi | Field aman dikembalikan |
|---|---|---|---|
| `GET /users/{id}` | Pengguna itu sendiri atau admin; tanpa login → 401; pengguna lain → 403 | `id` harus angka & ada (404 bila tidak) | `id`, `name`, `role` — tidak pernah `password_hash`, `internal_note`, bahkan `email` ke orang lain |
| `GET /orders/{id}` | Pemilik pesanan (`owner_id` == aktor) atau admin; orang lain → 403 | `id` angka & ada | `id`, `item`, `total` — `cost_price` (harga modal) tidak pernah keluar |
| `POST /users/{id}/role` | Admin saja; non-admin → 403 (termasuk mengubah role diri sendiri) | `role` wajib dari daftar putih `{user, admin}`, selain itu → 422 | `id`, `name`, `role` |

## Bukti IDOR ditolak

Di output `main.py`: Bimo (id 2) meminta `GET /users/1` dan
`GET /orders/1001` (milik Sari) — keduanya dijawab **403** oleh handler,
sementara Sari mengakses miliknya sendiri dan admin mengakses apa pun
berhasil 200. Whitelist field dibuktikan dengan assert himpunan kunci
respons persis sama dengan daftar aman.

Catatan desain: sebagian API memilih 404 (bukan 403) untuk objek orang lain
agar keberadaan id tidak bocor; di latihan ini 403 dipilih agar penolakannya
eksplisit terlihat. Yang tidak boleh adalah 200 berisi data orang lain.
