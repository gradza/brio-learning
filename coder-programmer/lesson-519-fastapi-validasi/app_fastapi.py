# Versi FastAPI asli lesson 519 — TIDAK dijalankan di mesin ini karena
# FastAPI belum terpasang (hanya dicek sintaksnya oleh main.py/catatan).
# Bila suatu saat `pip install fastapi httpx` dilakukan, jalankan:
#   uvicorn app_fastapi:app --reload
# lalu POST /products {"name": "Kopi", "price": -5}  -> 422
#      POST /products {"name": "Kopi", "price": "mahal"} -> 422
from fastapi import FastAPI
from pydantic import BaseModel, Field


class ProductIn(BaseModel):
    name: str
    price: float = Field(ge=0, description="Harga tidak boleh negatif")


app = FastAPI(title="Lesson 519 - Validasi Harga")


@app.post("/products", status_code=201)
def create_product(payload: ProductIn):
    return {"name": payload.name, "price": payload.price}
