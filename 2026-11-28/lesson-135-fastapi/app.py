"""FastAPI latihan L135: GET /buku/{id} 404 bila tidak ada,
POST /buku menolak harga negatif & judul kosong."""
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

app = FastAPI(title="Toko Buku Latihan")
buku = [
    {"id": 1, "judul": "Python untuk Pemula", "harga": 75000},
    {"id": 2, "judul": "Belajar FastAPI", "harga": 99000},
]

class BukuBaru(BaseModel):
    judul: str = Field(..., min_length=1)
    harga: float = Field(..., ge=0)

@app.get("/buku/{buku_id}")
def get_buku(buku_id: int):
    for b in buku:
        if b["id"] == buku_id:
            return b
    raise HTTPException(status_code=404, detail="Buku tidak ditemukan")

@app.post("/buku", status_code=201)
def tambah_buku(data: BukuBaru):
    baru = {"id": max(b["id"] for b in buku) + 1, "judul": data.judul, "harga": data.harga}
    buku.append(baru)
    return baru
