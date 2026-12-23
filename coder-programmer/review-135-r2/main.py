"""API katalog resep: kontrak FastAPI/Pydantic ditiru stdlib (FastAPI tak terinstal).

Aturan sama: ResepInput nama>=3, kategori Literal, waktu 1-240, porsi>=1,
bahan list>=1; POST 201 ResepOut tanpa catatan_internal; GET filter
kategori+maks_waktu; tak cocok -> 200 []; input melanggar -> 422.
"""
KATEGORI = {"makanan", "minuman", "camilan"}
db = [
    {"id": 1, "nama": "Nasi Goreng", "kategori": "makanan", "waktu_menit": 30, "porsi": 2, "bahan": ["nasi"], "catatan_internal": "perlu ditinjau"},
    {"id": 2, "nama": "Es Teh", "kategori": "minuman", "waktu_menit": 10, "porsi": 1, "bahan": ["teh"], "catatan_internal": "perlu ditinjau"},
    {"id": 3, "nama": "Kue Cubit", "kategori": "camilan", "waktu_menit": 20, "porsi": 4, "bahan": ["tepung"], "catatan_internal": "perlu ditinjau"},
]
def keluar(r): return {k: v for k, v in r.items() if k != "catatan_internal"}

def post_resep(body):
    galat = []
    if len(str(body.get("nama", ""))) < 3: galat.append("nama minimal 3 karakter")
    if body.get("kategori") not in KATEGORI: galat.append("kategori tidak valid")
    if not (isinstance(body.get("waktu_menit"), int) and 1 <= body["waktu_menit"] <= 240): galat.append("waktu_menit 1-240")
    if not (isinstance(body.get("porsi"), int) and body["porsi"] >= 1): galat.append("porsi minimal 1")
    if not (isinstance(body.get("bahan"), list) and len(body["bahan"]) >= 1): galat.append("bahan minimal 1")
    if galat: return 422, {"detail": galat}
    baru = {"id": max(r["id"] for r in db) + 1, **body, "catatan_internal": "perlu ditinjau"}
    db.append(baru)
    return 201, keluar(baru)

def get_resep(kategori=None, maks_waktu=None):
    if maks_waktu is not None and maks_waktu <= 0: return 422, {"detail": "maks_waktu > 0"}
    hasil = [keluar(r) for r in db
             if (kategori is None or r["kategori"] == kategori)
             and (maks_waktu is None or r["waktu_menit"] <= maks_waktu)]
    return 200, hasil

s, r = post_resep({"nama": "Jus Alpukat", "kategori": "minuman", "waktu_menit": 15, "porsi": 1, "bahan": ["alpukat"]})
print(s, r); assert s == 201 and "catatan_internal" not in r and r["id"] == 4
for body in ({"nama": "Sup X", "kategori": "sup", "waktu_menit": 10, "porsi": 1, "bahan": ["air"]},
             {"nama": "Sup Y", "kategori": "makanan", "waktu_menit": 0, "porsi": 1, "bahan": ["air"]}):
    s, r = post_resep(body); print(s, r); assert s == 422
assert len(db) == 4  # yang ditolak tidak tersimpan
s, r = get_resep(kategori="minuman", maks_waktu=15)
print(s, [x["nama"] for x in r]); assert s == 200 and {x["nama"] for x in r} == {"Es Teh", "Jus Alpukat"}
s, r = get_resep(kategori="camilan", maks_waktu=5)
print(s, r); assert (s, r) == (200, [])
print("135-r2 OK 201 tanpa internal, 422 input melanggar, filter ganda, kosong=[] 200 (pengganti stdlib, FastAPI tidak terinstal)")
