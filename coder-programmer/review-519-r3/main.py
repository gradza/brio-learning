"""519 r3 POST /pendaftaran-kursus 201.
fastapi tidak tersedia (terverifikasi ronde 2) -> substitusi stdlib handler
dengan struktur 422 loc/msg/type yang sama; padanan FastAPI ada di catatan.md.
"""
LEVELS = {"pemula", "menengah", "lanjut"}
handler_calls = 0

def validate(body, query):
    errs = []
    def err(loc, msg, typ): errs.append({"loc": loc, "msg": msg, "type": typ})
    nama = body.get("nama")
    if nama is None: err(["body", "nama"], "Field required", "missing")
    elif not isinstance(nama, str): err(["body", "nama"], "Input should be a valid string", "string_type")
    elif not 3 <= len(nama) <= 50: err(["body", "nama"], "String should have at least 3 characters" if len(nama) < 3 else "String should have at most 50 characters", "string_too_short" if len(nama) < 3 else "string_too_long")
    umur = body.get("umur")
    if umur is None: err(["body", "umur"], "Field required", "missing")
    elif not isinstance(umur, int) or isinstance(umur, bool): err(["body", "umur"], "Input should be a valid integer", "int_parsing")
    elif not 17 <= umur <= 60: err(["body", "umur"], "Input should be greater than or equal to 17" if umur < 17 else "Input should be less than or equal to 60", "greater_than_equal" if umur < 17 else "less_than_equal")
    level = body.get("level", "pemula")  # default pemula
    if level not in LEVELS: err(["body", "level"], "Input should be 'pemula', 'menengah' or 'lanjut'", "literal_error")
    if "catatan_internal" in body and body["catatan_internal"] is not None and not isinstance(body["catatan_internal"], str):
        err(["body", "catatan_internal"], "Input should be a valid string", "string_type")
    promo = query.get("kode_promo")  # opsional; bila dikirim min 4
    if promo is not None and len(promo) < 4:
        err(["query", "kode_promo"], "String should have at least 4 characters", "string_too_short")
    return errs, level

def handler(body, level):  # hanya jalan bila valid; response disaring
    global handler_calls; handler_calls += 1
    return {"nama": body["nama"], "level": level, "status": "terdaftar"}

def post(body, query=None):
    errs, level = validate(body, query or {})
    if errs: return 422, {"detail": errs}
    return 201, handler(body, level)

# 1 valid tanpa level/promo -> 201, default pemula, tanpa catatan_internal
s, b = post({"nama": "Ani", "umur": 20, "catatan_internal": "rahasia staf"})
assert s == 201 and b == {"nama": "Ani", "level": "pemula", "status": "terdaftar"}, (s, b)
assert "catatan_internal" not in b and handler_calls == 1
# 2 umur 16 -> 422
s, b = post({"nama": "Ani", "umur": 16})
assert s == 422 and b["detail"][0]["loc"] == ["body", "umur"], (s, b)
# 3 level ahli -> 422
s, b = post({"nama": "Ani", "umur": 20, "level": "ahli"})
assert s == 422 and b["detail"][0]["loc"] == ["body", "level"], (s, b)
# 4 promo AB -> 422 (query)
s, b = post({"nama": "Ani", "umur": 20}, {"kode_promo": "AB"})
assert s == 422 and b["detail"][0]["loc"] == ["query", "kode_promo"], (s, b)
assert handler_calls == 1, "handler tak boleh jalan pada gagal validasi"
# promo sah + level eksplisit tetap 201
s, b = post({"nama": "Budi", "umur": 30, "level": "lanjut"}, {"kode_promo": "HEMAT10"})
assert s == 201 and b["level"] == "lanjut" and handler_calls == 2
print("519 PASS: 201 default pemula tanpa catatan_internal; umur16/level ahli/promo AB -> 422 loc/msg/type; handler_calls tetap 1 saat gagal")
