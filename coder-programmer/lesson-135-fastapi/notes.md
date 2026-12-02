# L135 — FastAPI

Endpoint: GET /buku/{id} (404 bila tidak ada), POST /buku (Pydantic
menolak harga negatif, judul kosong, harga berupa teks — semua 422
dengan pesan error jelas). Diuji dengan TestClient di test_app.py:
semua 5 kasus lolos. Dokumentasi otomatis tersedia di /docs saat
server dijalankan.

## Kuis
Q: Apa keuntungan utama model Pydantic di FastAPI?
A: Memvalidasi tipe dan isi data secara otomatis dan memberi pesan
   error yang jelas. (opsi 1 — benar)
