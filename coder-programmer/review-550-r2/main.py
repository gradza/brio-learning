"""Access token 5 menit (HMAC, ala JWT) + refresh token 7 hari cookie httpOnly,
hash disimpan server-side, rotasi saat refresh, logout mencabut."""
import hashlib, hmac, secrets, time

SECRET = secrets.token_bytes(32)
refresh_store = {}  # hash -> {user, aktif, exp}

def buat_access(user, ttl=300):
    payload = f"{user}.{int(time.time()) + ttl}"
    sig = hmac.new(SECRET, payload.encode(), hashlib.sha256).hexdigest()
    return f"{payload}.{sig}"

def verifikasi_access(token):
    try:
        user, exp, sig = token.rsplit(".", 2)
    except ValueError:
        return None
    benar = hmac.new(SECRET, f"{user}.{exp}".encode(), hashlib.sha256).hexdigest()
    if not hmac.compare_digest(sig, benar) or int(exp) < time.time():
        return None
    return user

def terbitkan_pasangan(user):
    refresh = secrets.token_urlsafe(32)
    refresh_store[hashlib.sha256(refresh.encode()).hexdigest()] = {
        "user": user, "aktif": True, "exp": time.time() + 7 * 86400}
    cookie = f"refresh={refresh}; HttpOnly; Secure; SameSite=Strict; Path=/auth; Max-Age=604800"
    return buat_access(user), refresh, cookie

def refresh(cookie_token):
    rec = refresh_store.get(hashlib.sha256(cookie_token.encode()).hexdigest())
    if not rec or not rec["aktif"] or rec["exp"] < time.time():
        return 401, None
    rec["aktif"] = False  # rotasi: token lama mati
    return 200, terbitkan_pasangan(rec["user"])

def logout(cookie_token):
    rec = refresh_store.get(hashlib.sha256(cookie_token.encode()).hexdigest())
    if rec: rec["aktif"] = False
    return "refresh=; HttpOnly; Secure; SameSite=Strict; Path=/auth; Max-Age=0"

access, ref1, cookie = terbitkan_pasangan("rani")
assert "HttpOnly" in cookie and "Secure" in cookie and "SameSite=Strict" in cookie
assert verifikasi_access(access) == "rani"
status, pasangan2 = refresh(ref1)                 # skenario 1: refresh berhasil
assert status == 200
access2, ref2, _ = pasangan2
assert refresh(ref1)[0] == 401                    # skenario 2: token lama ditolak
logout(ref2)
assert refresh(ref2)[0] == 401                    # skenario 3: sesudah logout ditolak
assert verifikasi_access(access2) == "rani"       # access lama masih valid s.d. 5 menit (stateless)
print("550 r2 PASS")
# Mengapa lebih aman: access berumur 5 menit membatasi jendela curi, refresh tidak
# terbaca JavaScript (httpOnly) dan bisa dicabut/di-rotate server-side, berbeda
# dengan JWT panjang di localStorage yang bisa dicuri XSS dan tidak bisa dicabut.
