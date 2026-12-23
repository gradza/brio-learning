"""503: FastAPI nyata - endpoint, validasi Pydantic, pencarian."""
from fastapi import FastAPI
from pydantic import BaseModel, Field

app = FastAPI(title="Latihan 503")
produk = [{"nama": "buku", "harga": 60000}, {"nama": "tas", "harga": 40000}]

class Produk(BaseModel):
    nama: str
    harga: float = Field(gt=0)          # harga negatif -> 422

@app.get("/produk")
def daftar():
    return produk

@app.get("/produk/cari")
def cari(q: str):
    return [p for p in produk if q.lower() in p["nama"].lower()]

@app.post("/produk", status_code=201)
def tambah(p: Produk):
    produk.append(p.model_dump())
    return p
