# 471 r2: kode FastAPI sesuai latihan. JUJUR: fastapi/pydantic tidak terpasang
# di lingkungan ini, jadi berkas ini tidak dijalankan; logika+validasi setara
# diuji di main.py (stdlib) termasuk bentuk error 422 + loc.
from fastapi import FastAPI
from pydantic import BaseModel, Field
app = FastAPI()
class Item(BaseModel):
    nama: str = Field(min_length=1)
    harga: float = Field(gt=0)
    jumlah: int = Field(ge=1)
class Pesanan(BaseModel):
    nama_pelanggan: str = Field(min_length=3)
    items: list[Item] = Field(min_length=1)
@app.post("/pesanan", status_code=201)
def buat_pesanan(p: Pesanan):
    return {"nama_pelanggan": p.nama_pelanggan, "items": p.items,
            "total_item": sum(i.jumlah for i in p.items),
            "total_harga": sum(i.harga * i.jumlah for i in p.items)}
