"""469 r2: mass assignment + validasi berlapis, handler PATCH /profile (model stdlib)."""
profil = {"nama": "Brio", "bio": "agen", "role": "user",
          "password_hash": "RAHASIA", "token": "RAHASIA"}
IZIN = {"nama", "bio"}
def patch_profile(payload):
    if set(payload) - IZIN:
        return 400, {"error": "field tidak diizinkan"}  # generik, tanpa stack trace
    if "nama" in payload and (not isinstance(payload["nama"], str) or not 1 <= len(payload["nama"]) <= 50):
        return 400, {"error": "nama tidak valid"}
    if "bio" in payload and (not isinstance(payload["bio"], str) or len(payload["bio"]) > 200):
        return 400, {"error": "bio tidak valid"}
    profil.update(payload)
    return 200, {"nama": profil["nama"], "bio": profil["bio"], "role": profil["role"]}
serangan = [
    {"nama": "X", "role": "admin"},          # field terlarang
    {"nama": "X", "isAdmin": True},
    {"bio": "x" * 500},                       # bio terlalu panjang
    {"umur": -5},                             # field tak dikenal + nilai invalid
    {"hobi": "lari"},                         # tak dikenal
]
for p in serangan:
    kode, body = patch_profile(p)
    assert kode == 400 and "RAHASIA" not in str(body), (p, kode, body)
    print("ditolak 400:", list(p))
kode, body = patch_profile({"nama": "Melatix", "bio": "halo"})
assert kode == 200 and profil["role"] == "user" and "password_hash" not in body
print("valid 200:", body, "| role tetap user")
print("469 r2 OK")
