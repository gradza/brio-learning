# L133 — Audit Keamanan API (3 endpoint latihan)

| # | Temuan | Perbaikan |
|---|--------|-----------|
| 1 | Endpoint profil tanpa autentikasi | Token wajib via `butuh_auth()` |
| 2 | Query digabung dari string (`... WHERE name = '` + input + `'`) — SQL injection | Query berparameter `?` (sqlite3) |
| 3 | Error menampilkan detail database | Pesan umum "Data tidak ditemukan" |

Uji di `api_aman.py`: tanpa token ditolak, user-2 tidak bisa mengambil
data user-1 (ganti ID di URL), pemilik sah berhasil, injection
`x' OR '1'='1` mengembalikan 0 baris.

## Kuis
Q: Manakah contoh broken access control?
A: Pengguna biasa bisa menghapus data pengguna lain hanya dengan
   mengganti ID di URL. (opsi 1 — benar)
