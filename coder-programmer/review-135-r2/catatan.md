# Review 135 ronde 2 — FastAPI
Filter tanpa hasil = 200 [] (permintaan valid, koleksi kosong); input melanggar skema = 422 (permintaan tak valid, endpoint tak dijalankan). response_model ResepOut menyembunyikan catatan_internal.
FastAPI/Pydantic tidak terinstal di VM: kontrak yang sama diimplementasikan stdlib dan diuji; tidak diklaim jalan di /docs.
Kuis: kategori & batas query parameter; batas=abc gagal validasi int -> 422, endpoint tidak dijalankan.
