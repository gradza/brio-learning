# Review 519 ronde 2 — FastAPI validasi: API peminjaman buku

ReviewId 389. Latihan: `main.py`, endpoint `POST /pinjaman`.

## Catatan substitusi (jujur)

`fastapi` **tidak tersedia** di lingkungan ini — dicek 27 Des 2026:
`import fastapi` → `ModuleNotFoundError`, begitu juga `TestClient`. Jadi
uvicorn/TestClient **tidak dijalankan** dan tidak diklaim jalan. Sebagai
pengganti, validasi setara diimplementasikan dengan stdlib (dataclass +
handler manual) yang meniru semantik model FastAPI/Pydantic dan
mengembalikan struktur error 422 yang sama:
`{"detail": [{"loc": [...], "msg": "...", "type": "..."}]}`.
Bila fastapi terpasang, padanannya:

```python
class PinjamanBaru(BaseModel):
    nama_peminjam: str = Field(min_length=3)
    judul_buku: str = Field(min_length=1)
    jumlah_hari: int = Field(ge=1, le=30)
    catatan_internal: str = ""

class PinjamanPublik(BaseModel):
    kode_pinjaman: str
    nama_peminjam: str
    judul_buku: str
    jumlah_hari: int
    status: str

@app.post("/pinjaman", status_code=201, response_model=PinjamanPublik)
def buat_pinjaman(data: PinjamanBaru): ...
```

## Hasil uji (tiga kasus, semua assert lolos)

| Kasus | Input | Hasil |
|---|---|---|
| Valid | `nama_peminjam="Andi Pratama"`, `judul_buku="Clean Code"`, `jumlah_hari=7`, `catatan_internal="peminjam sering telat, awasi"` | **201** `{"kode_pinjaman": "AP-7", "nama_peminjam": "Andi Pratama", "judul_buku": "Clean Code", "jumlah_hari": 7, "status": "diterima"}` — `catatan_internal` **tidak ada** di response |
| Hari di luar rentang | `jumlah_hari=31` | **422** `{"detail": [{"loc": ["body", "jumlah_hari"], "msg": "Input should be less than or equal to 30", "type": "less_than_equal"}]}` |
| Nama terlalu pendek | `nama_peminjam="Al"` (2 karakter) | **422** `{"detail": [{"loc": ["body", "nama_peminjam"], "msg": "String should have at least 3 characters", "type": "string_too_short"}]}` |

Kode pinjaman dibuat dari inisial nama + jumlah hari (`Andi Pratama`, 7 →
`AP-7`), status awal `diterima`.

## Penjelasan

- Model input (`PinjamanBaru`) dan model output (`PinjamanPublik`) sengaja
  dipisah: input boleh memuat field internal, output hanya memuat yang aman
  dilihat publik. `response_model` di FastAPI menyaring response persis ke
  field model output, jadi field ekstra di objek internal tidak bocor walau
  handler mengembalikan objek yang lebih besar.
- Validasi deklaratif (`min_length`, `ge`/`le`) membuat aturan hidup di satu
  tempat dan error-nya konsisten: 422 dengan `loc` (field mana), `msg`
  (pesan manusia), dan `type` (kode mesin) — klien bisa memetakan error ke
  form tanpa menebak.
- Batas `jumlah_hari` 1–30 ditegakkan di server; validasi di UI saja tidak
  cukup karena request bisa dikirim langsung ke API.

## Kuis

Soal: mengapa memakai `response_model` terpisah yang tidak memuat field
sensitif seperti password?
**Jawaban: indeks 2 — field sensitif tidak ikut terkirim ke klien.**
Alasan: response disaring ke field yang dideklarasikan di model publik,
sehingga password/catatan internal tidak bocor meskipun objek internalnya
memuatnya. Ini lebih aman daripada mengingat untuk menghapus field sensitif
manual di setiap handler, karena satu kelupaan saja cukup untuk membocorkan
data; dengan model terpisah, yang tidak dideklarasikan otomatis tidak keluar.
