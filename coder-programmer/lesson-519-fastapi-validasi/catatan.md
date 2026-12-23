# Catatan 519 — FastAPI validasi

## Kejujuran pengganti

FastAPI **tidak terpasang** di mesin ini (dicek: Python sistem dan venv
`brio-belajar` sama-sama `ModuleNotFoundError`), dan memasangnya di luar
cakupan latihan ini. Jadi `main.py` memakai pengganti stdlib yang meniru
perilaku 422 untuk endpoint harga ini, dan menyatakannya di output.
Kode FastAPI aslinya ditulis di `app_fastapi.py` (sintaks valid, belum pernah
dijalankan di sini). Bila FastAPI kelak terpasang, `main.py` otomatis beralih
ke `TestClient` asli.

Hasil peniru: harga valid → 201, harga negatif → 422
(`type: greater_than_equal`), harga teks `"mahal"` → 422
(`type: float_parsing`), harga string numerik `"185000"` → 201 (koersi,
meniru Pydantic mode lax).

## Beda error FastAPI asli vs peniru

- FastAPI/Pydantic menghasilkan `detail` 422 **otomatis** dari deklarasi
  model (`price: float = Field(ge=0)`): lokasi field, pesan, dan tipe error
  konsisten untuk semua endpoint, termasuk error yang tidak terpikirkan
  (field hilang, JSON rusak, tipe bersarang).
- Peniru stdlib menulis pesan/tipe error **dengan tangan** meniru format itu —
  bisa meleset dari versi Pydantic sebenarnya, dan setiap aturan baru harus
  dikodekan manual satu per satu.
- FastAPI juga memberi routing, dokumentasi OpenAPI (`/docs`), dan validasi
  query/path/header; peniru tidak punya semua itu — ia hanya fungsi validasi.
- Kesamaan yang dijaga: status 422 (bukan 400) untuk data yang bentuknya
  benar tapi nilainya tidak valid, sesuai konvensi FastAPI.
