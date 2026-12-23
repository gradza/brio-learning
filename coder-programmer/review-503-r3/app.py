"""Struktur FastAPI ASLI untuk API Reservasi Ruang Belajar (review 503 r3).

Berkas ini TIDAK dijalankan di lingkungan ini karena FastAPI tidak tersedia
(terverifikasi: `import fastapi` gagal). Ia menunjukkan bentuk kode yang
sebenarnya; perilaku yang sama diuji lewat peniru stdlib di main.py.
Jalankan dengan: uvicorn app:app --reload   (setelah pip install fastapi)
"""

from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel, Field

app = FastAPI(title="Reservasi Ruang Belajar")


class ReservasiMasuk(BaseModel):
    nama_pemesan: str = Field(min_length=3,
                              description="Nama pemesan ruang belajar",
                              examples=["Ani"])
    ruangan: str = Field(min_length=1,
                         description="Nama/kode ruangan",
                         examples=["Ruang A1"])
    jumlah_orang: int = Field(ge=1, le=20,
                              description="Jumlah orang, 1 sampai 20",
                              examples=[4])
    catatan_internal: str | None = Field(
        default=None,
        description="Catatan internal petugas, tidak ditampilkan",
        examples=["minta proyektor"])


class ReservasiKeluar(BaseModel):
    id: int
    nama_pemesan: str
    ruangan: str
    jumlah_orang: int
    # catatan_internal sengaja tidak ada: response_model menyaringnya keluar.


_data: list[dict] = []
_id_berikutnya = 1


@app.post("/reservasi", status_code=201, response_model=ReservasiKeluar)
def buat_reservasi(masuk: ReservasiMasuk):
    global _id_berikutnya
    record = {"id": _id_berikutnya, **masuk.model_dump()}
    _id_berikutnya += 1
    _data.append(record)
    return record


# Urutan pendaftaran penting: /reservasi/ringkasan HARUS didaftarkan sebelum
# /reservasi/{id}, kalau tidak "ringkasan" tertangkap sebagai nilai id.
@app.get("/reservasi/ringkasan")
def ringkasan():
    per_ruangan: dict[str, int] = {}
    for r in _data:
        per_ruangan[r["ruangan"]] = per_ruangan.get(r["ruangan"], 0) + 1
    return {"total_reservasi": len(_data),
            "total_orang": sum(r["jumlah_orang"] for r in _data),
            "per_ruangan": per_ruangan}


@app.get("/reservasi/{reservasi_id}", response_model=ReservasiKeluar)
def ambil_reservasi(reservasi_id: int):
    for r in _data:
        if r["id"] == reservasi_id:
            return r
    raise HTTPException(status_code=404, detail="reservasi tidak ditemukan")


@app.get("/reservasi", response_model=list[ReservasiKeluar])
def daftar_reservasi(
        limit: int = Query(default=10, ge=1, le=50,
                           description="Maksimum item per halaman (1-50)",
                           examples=[10]),
        offset: int = Query(default=0, ge=0,
                            description="Jumlah item yang dilewati",
                            examples=[0])):
    return _data[offset:offset + limit]
