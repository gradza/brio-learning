"""tokenVersion (klaim tv) + logout-all mencabut JWT sebelum kedaluwarsa.
JWT stateless murni tak bisa dicabut seketika karena server tak menyimpan status;
cek tv ke server tiap request menukar kemurnian stateless dengan kemampuan cabut,
mirip session cookie yang memang selalu cek server tapi lebih sederhana dicabut."""
import hashlib, hmac, json, base64, secrets, time

SECRET = secrets.token_bytes(32)
users = {"rani": {"tokenVersion": 1}}

def b64(b): return base64.urlsafe_b64encode(b).rstrip(b"=").decode()

def login(user):
    payload = {"sub": user, "tv": users[user]["tokenVersion"], "exp": int(time.time()) + 3600}
    isi = b64(json.dumps(payload).encode())
    sig = b64(hmac.new(SECRET, isi.encode(), hashlib.sha256).digest())
    return f"{isi}.{sig}"

def middleware(token):
    try:
        isi, sig = token.rsplit(".", 1)
        benar = b64(hmac.new(SECRET, isi.encode(), hashlib.sha256).digest())
        if not hmac.compare_digest(sig, benar): return 401, None
        payload = json.loads(base64.urlsafe_b64decode(isi + "=="))
    except Exception:
        return 401, None
    if payload["exp"] < time.time(): return 401, None
    if payload["tv"] != users[payload["sub"]]["tokenVersion"]: return 401, None
    return 200, payload["sub"]

def get_me(token): return middleware(token)
def logout_all(token):
    status, user = middleware(token)
    if status != 200: return 401
    users[user]["tokenVersion"] += 1
    return 200

token_a = login("rani")
assert get_me(token_a) == (200, "rani")       # tahap 1
assert logout_all(token_a) == 200
assert get_me(token_a)[0] == 401              # tahap 2: dicabut walau belum exp
token_b = login("rani")
assert get_me(token_b) == (200, "rani")       # tahap 3: login ulang berhasil
print("550 r3 PASS")
