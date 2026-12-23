# 471 r3: kode FastAPI sesuai latihan. JUJUR: fastapi/pydantic tak terpasang
# di sini; tidak dijalankan. Validasi setara diuji di main.py (stdlib).
from enum import Enum
from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel, Field
app = FastAPI()
class Level(str, Enum):
    pemula = "pemula"; menengah = "menengah"; lanjut = "lanjut"
class Pendaftaran(BaseModel):
    nama: str = Field(min_length=3, max_length=50)
    usia: int = Field(ge=12, le=80)
    jumlah_kursi: int = Field(ge=1, le=5)
    level: Level
    catatan: str | None = None
    kode_promo: str | None = Field(default=None, pattern=r"^[A-Z]{3}[0-9]{2}$")
class PendaftaranOut(BaseModel):
    id: int; nama: str; jumlah_kursi: int; level: Level; total_bayar: float
data = []
@app.post("/pendaftaran", status_code=201, response_model=PendaftaranOut)
def daftar(p: Pendaftaran):
    total = p.jumlah_kursi * 150000
    if p.kode_promo: total *= 0.9
    baru = {"id": len(data) + 1, **p.model_dump(), "total_bayar": total}
    data.append(baru); return baru
@app.get("/pendaftaran/{pendaftaran_id}", response_model=PendaftaranOut)
def ambil(pendaftaran_id: int = Field(gt=0)):
    for d in data:
        if d["id"] == pendaftaran_id: return d
    raise HTTPException(404, "tidak ditemukan")
@app.get("/pendaftaran", response_model=list[PendaftaranOut])
def daftar_semua(limit: int = Query(default=10, ge=1, le=20)):
    return data[:limit]
