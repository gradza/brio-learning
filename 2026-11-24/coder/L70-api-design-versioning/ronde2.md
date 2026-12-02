# L70 Ronde 2 — Versioning & error handling (latihan BARU)

## Strategi versioning (3 pilihan)
1. URL path `/v1/...` (dipakai di ronde 1) — paling jelas, mudah di-cache & di-dokumentasi.
2. Header `Accept: application/vnd.perpus.v1+json` — URL bersih, tapi sulit dicoba di browser.
3. Query `?version=1` — mudah tapi berantakan & merusak cache key.
Pilihan: URL path (praktik umum GitHub/Stripe-era awal).

## Aturan perubahan
- v1 -> v2 hanya bila ada BREAKING change (hapus field, ubah arti field, hapus endpoint).
- Tambah field/endpoint baru = tetap v1 (backward compatible).
- v1 dipertahankan minimal 6 bulan setelah v2 rilis + header `Deprecation: true`.

## Format error konsisten
```json
{ "error": { "code": "BUKU_TIDAK_TERSEDIA", "message": "buku sedang dipinjam", "status": 409 } }
```
## Validasi input (422)
POST /v1/peminjaman tanpa buku_id -> 422 { "error": "buku_id wajib diisi" }.
