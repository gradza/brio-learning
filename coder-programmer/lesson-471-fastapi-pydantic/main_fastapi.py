# Artefak kode FastAPI ASLI — TIDAK dijalankan di mesin ini (fastapi/pydantic tidak terinstal).
# Jalankan di lingkungan yang punya fastapi+uvicorn: uvicorn main_fastapi:app
from fastapi import FastAPI
from pydantic import BaseModel, Field

app = FastAPI()
produk = []

class ProdukIn(BaseModel):
    nama: str = Field(min_length=1)
    harga: float = Field(gt=0)          # harga>0; pelanggaran -> 422 otomatis

@app.post("/produk", status_code=201)
def buat(p: ProdukIn):
    item = {"id": len(produk) + 1, **p.model_dump()}
    produk.append(item)
    return item

@app.get("/produk")
def daftar():
    return produk
