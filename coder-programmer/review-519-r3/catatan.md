# 519 r3 (reviewId 393) — POST /pendaftaran-kursus 201

Jujur soal substitusi: `fastapi` tidak tersedia (terverifikasi ronde 2), jadi main.py memakai handler stdlib yang meniru struktur error 422 FastAPI/Pydantic (`detail: [{loc, msg, type}]`), default, dan penyaringan response. Logika validasinya sama; yang belum teruji adalah framework-nya sendiri.

Spesifikasi: body `nama` 3–50, `umur` 17–60, `level` pemula/menengah/lanjut (default pemula), `catatan_internal` opsional; query `kode_promo` opsional, min 4 bila dikirim; response 201 hanya `nama, level, status=terdaftar`.

Padanan FastAPI:
```python
from enum import Enum
from fastapi import FastAPI, Query
from pydantic import BaseModel, Field
class Level(str, Enum): pemula="pemula"; menengah="menengah"; lanjut="lanjut"
class PesertaIn(BaseModel):
    nama: str = Field(min_length=3, max_length=50)
    umur: int = Field(ge=17, le=60)
    level: Level = Level.pemula
    catatan_internal: str | None = None
class PesertaOut(BaseModel): nama: str; level: Level; status: str
@app.post("/pendaftaran-kursus", status_code=201, response_model=PesertaOut)
def daftar(p: PesertaIn, kode_promo: str | None = Query(None, min_length=4)):
    return {"nama": p.nama, "level": p.level, "status": "terdaftar", "catatan_internal": p.catatan_internal}
```
Uji 4 kasus di main.py: valid tanpa level/promo 201 tanpa `catatan_internal`; umur 16 → 422; level `ahli` → 422; promo `AB` → 422; penghitung membuktikan handler tak jalan pada gagal validasi.

## Kuis
`response_model=PesertaOut` (nama+status), handler mengembalikan `catatan_internal` — benar **idx1: hanya nama+status yang disaring keluar**.
Alasan: response_model adalah allowlist output; field ekstra dari handler dibuang sebelum serialisasi, jadi data internal tak bocor walau handler ceroboh — pertahanan di batas response, bukan mengandalkan handler ingat menghapusnya.
