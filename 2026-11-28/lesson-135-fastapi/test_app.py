"""Uji via TestClient (venv-lesson). Jalankan dari dir ini:
../venv-lesson/bin/python test_app.py"""
from fastapi.testclient import TestClient
from app import app

c = TestClient(app)
r = c.get("/buku/1"); print("GET /buku/1:", r.status_code, r.json())
assert r.status_code == 200
r = c.get("/buku/99"); print("GET /buku/99:", r.status_code, r.json())
assert r.status_code == 404 and r.json()["detail"] == "Buku tidak ditemukan"
r = c.post("/buku", json={"judul": "Baru", "harga": -5000})
print("POST harga negatif:", r.status_code, r.json())
assert r.status_code == 422
r = c.post("/buku", json={"judul": "", "harga": 10000})
print("POST judul kosong:", r.status_code, r.json())
assert r.status_code == 422
r = c.post("/buku", json={"judul": "Judul teks?", "harga": "mahal"})
print("POST harga berupa teks:", r.status_code, r.json())
assert r.status_code == 422
r = c.post("/buku", json={"judul": "Buku Baru", "harga": 45000})
print("POST valid:", r.status_code, r.json())
assert r.status_code == 201
print("Semua uji FastAPI lolos. /docs tersedia saat server jalan (uvicorn).")
