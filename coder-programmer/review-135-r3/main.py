"""API katalog kursus: kontrak FastAPI/Pydantic ditiru stdlib (tak terinstal).
201 dibuat, 400 body kosong, 404 id tak ada, 409 judul duplikat, 422 validasi."""
KATEGORI = {"pemrograman", "data", "desain"}
db = [
    {"id": 1, "judul": "Python Dasar", "kategori": "pemrograman", "harga": 100000, "durasi_jam": 10, "level": "pemula", "catatan_internal": "x"},
    {"id": 2, "judul": "Python Lanjutan", "kategori": "pemrograman", "harga": 200000, "durasi_jam": 20, "level": "lanjutan", "catatan_internal": "x"},
    {"id": 3, "judul": "Statistik Data", "kategori": "data", "harga": 150000, "durasi_jam": 15, "level": "pemula", "catatan_internal": "x"},
    {"id": 4, "judul": "Desain UI", "kategori": "desain", "harga": 120000, "durasi_jam": 8, "level": "pemula", "catatan_internal": "x"},
    {"id": 5, "judul": "Machine Learning", "kategori": "data", "harga": 300000, "durasi_jam": 40, "level": "lanjutan", "catatan_internal": "x"},
]
def keluar(r): return {k: v for k, v in r.items() if k != "catatan_internal"}
def validasi(body, sebagian=False):
    g = []
    if not sebagian or "judul" in body:
        if len(str(body.get("judul", ""))) < 3: g.append("judul>=3")
    if not sebagian or "kategori" in body:
        if body.get("kategori") not in KATEGORI: g.append("kategori enum")
    if not sebagian or "harga" in body:
        if not (isinstance(body.get("harga"), (int, float)) and body["harga"] >= 0): g.append("harga>=0")
    if not sebagian or "durasi_jam" in body:
        if not (isinstance(body.get("durasi_jam"), (int, float)) and 0 < body["durasi_jam"] <= 100): g.append("durasi 0-100")
    return g

def post(body):
    if validasi(body): return 422, {"detail": validasi(body)}
    if any(r["judul"].lower() == body["judul"].lower() for r in db): return 409, {"detail": "judul duplikat"}
    baru = {"id": max(r["id"] for r in db) + 1, "level": "pemula", **body}
    db.append(baru); return 201, keluar(baru)

def get(q=None, kategori=None, harga_maks=None, limit=5, offset=0):
    if not (1 <= limit <= 20) or offset < 0 or (harga_maks is not None and harga_maks < 0):
        return 422, {"detail": "query tidak valid"}
    hasil = [r for r in db if (q is None or q.lower() in r["judul"].lower())
             and (kategori is None or r["kategori"] == kategori)
             and (harga_maks is None or r["harga"] <= harga_maks)]
    return 200, [keluar(r) for r in hasil[offset:offset+limit]]

def patch(id_, body):
    if not body: return 400, {"detail": "body kosong"}
    if validasi(body, sebagian=True): return 422, {"detail": validasi(body, True)}
    for r in db:
        if r["id"] == id_:
            r.update(body)  # hanya field terkirim (exclude_unset)
            return 200, keluar(r)
    return 404, {"detail": "tidak ditemukan"}

s, r = post({"judul": "Rust Dasar", "kategori": "pemrograman", "harga": 180000, "durasi_jam": 12, "catatan_internal": "rahasia"})
print(s, r); assert s == 201 and "catatan_internal" not in r
s, _ = post({"judul": "python dasar", "kategori": "pemrograman", "harga": 1, "durasi_jam": 1})
print("duplikat:", s); assert s == 409
s, r = get(q="python", kategori="pemrograman", limit=1)
print(s, [x["judul"] for x in r]); assert s == 200 and len(r) == 1
s, r = patch(1, {"harga": 90000})
print(s, r["judul"], r["harga"]); assert r["judul"] == "Python Dasar" and r["harga"] == 90000
assert patch(1, {"harga": -5})[0] == 422 and get(limit=0)[0] == 422
assert patch(999, {"harga": 1})[0] == 404 and patch(1, {})[0] == 400
assert get(q="tidak-ada") == (200, [])
print("135-r3 OK 201/400/404/409/422 terbukti (pengganti stdlib, FastAPI tidak terinstal)")
