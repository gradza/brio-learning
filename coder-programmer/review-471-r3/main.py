"""471 r3: validasi setara Pendaftaran/PendaftaranOut (stdlib; fastapi tak ada)."""
import re
LEVEL = {"pemula", "menengah", "lanjut"}
data = []
def daftar(p):
    err = []
    if not isinstance(p.get("nama"), str) or not 3 <= len(p["nama"]) <= 50: err.append("nama")
    if not isinstance(p.get("usia"), int) or not 12 <= p["usia"] <= 80: err.append("usia")
    if not isinstance(p.get("jumlah_kursi"), int) or not 1 <= p["jumlah_kursi"] <= 5: err.append("jumlah_kursi")
    if p.get("level") not in LEVEL: err.append("level")
    promo = p.get("kode_promo")
    if promo is not None and not re.fullmatch(r"[A-Z]{3}[0-9]{2}", promo): err.append("kode_promo")
    if err: return 422, {"detail": err}
    total = p["jumlah_kursi"] * 150000 * (0.9 if promo else 1)
    baru = {"id": len(data) + 1, "nama": p["nama"], "jumlah_kursi": p["jumlah_kursi"],
            "level": p["level"], "total_bayar": total}
    data.append({**p, **baru})
    return 201, baru  # PendaftaranOut: tanpa usia/catatan/kode_promo
def ambil(pid):
    if pid <= 0: return 422, {"detail": ["id gt 0"]}
    for d in data:
        if d["id"] == pid:
            return 200, {k: d[k] for k in ("id", "nama", "jumlah_kursi", "level", "total_bayar")}
    return 404, {"detail": "tidak ditemukan"}
base = {"nama": "Melatix", "usia": 30, "jumlah_kursi": 2, "level": "pemula"}
kode, body = daftar(dict(base)); assert kode == 201 and body["total_bayar"] == 300000, body
kode, body = daftar({**base, "kode_promo": "PYT10"})
assert kode == 201 and body["total_bayar"] == 270000, body  # diskon 10%
assert not {"usia", "catatan", "kode_promo"} & set(body)
for payload in [{**base, "level": "ahli"}, {**base, "jumlah_kursi": 6}, {**base, "kode_promo": "promo"}]:
    kode, _ = daftar(payload); assert kode == 422, payload
assert ambil(0)[0] == 422 and ambil(999)[0] == 404 and ambil(1)[0] == 200
print("201 tanpa promo=300000, PYT10=270000; level/kursi/promo invalid 422; id0 422; id999 404")
print("471 r3 OK")
