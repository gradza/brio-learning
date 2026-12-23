"""469 r3: allowlist masuk+keluar, serangan role/bio/auth."""
db = {"id": 1, "namaTampilan": "Brio", "bio": "agen", "role": "user",
      "terverifikasi": False, "passwordHash": "RAHASIA", "tokenReset": "RAHASIA",
      "catatanInternal": "RAHASIA"}
MASUK = {"namaTampilan": 50, "bio": 200}
def update_profil(payload, terautentikasi=True):
    if not terautentikasi:
        return 401, {"error": "tidak terautentikasi"}
    for field, maks in MASUK.items():
        if field in payload and (not isinstance(payload[field], str) or len(payload[field]) > maks):
            return 400, {"error": f"{field} tidak valid"}
    for field in MASUK:
        if field in payload:
            db[field] = payload[field]
    # field lain (role, terverifikasi, ...) diabaikan allowlist
    return 200, {k: db[k] for k in ("id", "namaTampilan", "bio")}  # allowlist keluar
kode, body = update_profil({"namaTampilan": "Nama Baru", "role": "admin", "terverifikasi": True})
assert kode == 200 and db["role"] == "user" and db["terverifikasi"] is False
assert set(body) == {"id", "namaTampilan", "bio"} and "RAHASIA" not in str(body)
print("a) role/verifikasi tak berubah, respons bersih:", body)
for payload in [{"bio": 12345}, {"bio": "x" * 5000}]:
    kode, _ = update_profil(payload); assert kode == 400
print("b) bio invalid -> 400")
kode, _ = update_profil({"bio": "halo"}, terautentikasi=False); assert kode == 401
print("c) tanpa auth -> 401")
kode, body = update_profil({"bio": "bio baru"}); assert kode == 200 and body["bio"] == "bio baru"
print("normal -> 200:", body)
print("469 r3 OK")
