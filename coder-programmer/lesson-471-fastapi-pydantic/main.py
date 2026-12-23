"""471 FastAPI+Pydantic.
PENGGANTI JUJUR: fastapi & pydantic TIDAK terinstal di mesin ini, jadi
main_fastapi.py (kode asli) TIDAK dijalankan. Yang dijalankan: simulasi
setara perilaku validasi skema (422/201/GET list) di Python murni."""
from pathlib import Path
artefak = (Path(__file__).parent / "main_fastapi.py").read_text()
assert "from fastapi import FastAPI" in artefak and "Field(gt=0)" in artefak
assert "status_code=201" in artefak

produk = []
def post_produk(body):
    # Setara validasi Pydantic ProdukIn(nama: str min 1, harga: float > 0)
    galat = []
    if not isinstance(body.get("nama"), str) or not body["nama"].strip():
        galat.append("nama wajib")
    harga = body.get("harga")
    if not isinstance(harga, (int, float)) or isinstance(harga, bool) or harga <= 0:
        galat.append("harga harus > 0")
    if galat:
        return 422, {"detail": galat}
    item = {"id": len(produk) + 1, "nama": body["nama"], "harga": harga}
    produk.append(item)
    return 201, item

def get_produk():
    return 200, list(produk)

assert post_produk({"nama": "Kopi", "harga": 0})[0] == 422
assert post_produk({"nama": "Kopi", "harga": -5})[0] == 422
assert post_produk({"nama": "", "harga": 1000})[0] == 422
kode, item = post_produk({"nama": "Kopi", "harga": 25000})
assert kode == 201 and item["id"] == 1
kode, daftar = get_produk()
assert kode == 200 and len(daftar) == 1 and daftar[0]["nama"] == "Kopi"
print("OK 471: simulasi 422/201/GET lulus; main_fastapi.py artefak asli TIDAK dijalankan (tidak terinstal)")
