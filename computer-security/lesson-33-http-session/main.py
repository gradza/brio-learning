"""HTTP untuk hunter: parser request/response mentah + audit cookie/session (lab lokal)."""
import secrets

def parse(raw: str):
    head, _, body = raw.partition("\r\n\r\n")
    lines = head.split("\r\n")
    headers = {}
    for ln in lines[1:]:
        k, _, v = ln.partition(":")
        headers.setdefault(k.strip().lower(), []).append(v.strip())
    return lines[0], headers, body

def audit_set_cookie(value: str) -> list[str]:
    parts = [p.strip() for p in value.split(";")]
    attrs = {p.split("=")[0].lower(): (p.split("=", 1)[1] if "=" in p else True) for p in parts[1:]}
    issues = []
    if "httponly" not in attrs: issues.append("tanpa HttpOnly: JS bisa membaca cookie (risiko XSS)")
    if "secure" not in attrs: issues.append("tanpa Secure: cookie bisa terkirim via HTTP")
    if str(attrs.get("samesite", "")).lower() not in ("lax", "strict"): issues.append("SameSite lemah/tidak ada")
    if attrs.get("path") != "/": issues.append("Path tidak dibatasi ke /")
    return issues

class SessionStore:
    def __init__(self): self.s = {}
    def login(self, user, old_id=None):
        if old_id: self.s.pop(old_id, None)          # rotasi: id lama mati (anti fixation)
        sid = secrets.token_urlsafe(32)              # acak, panjang
        self.s[sid] = user
        return sid
    def who(self, sid): return self.s.get(sid)
    def logout(self, sid): self.s.pop(sid, None)     # invalidasi server-side

# Ronde 1: baca mentah request/response contoh pelajaran
req = "GET /profil HTTP/1.1\r\nHost: lab.local\r\nCookie: session=abc123; theme=light\r\n\r\n"
line, h, _ = parse(req)
assert line == "GET /profil HTTP/1.1" and h["host"] == ["lab.local"]
resp = ("HTTP/1.1 200 OK\r\nSet-Cookie: session=xyz789; HttpOnly; Secure; "
        "SameSite=Lax; Path=/\r\nContent-Type: text/html\r\n\r\n<halaman>")
line, h, body = parse(resp)
assert line.startswith("HTTP/1.1 200") and audit_set_cookie(h["set-cookie"][0]) == []

# Ronde 2: cookie lemah terdeteksi semua kekurangannya
weak = audit_set_cookie("session=abc123")
assert len(weak) == 4, weak
assert audit_set_cookie("session=x; HttpOnly; Secure; SameSite=None; Path=/")  # None tanpa alasan = lemah

# Ronde 3: tanpa cookie / id hasil fixation / sesudah logout -> akses privat ditolak
st = SessionStore()
fixated = "id-ditanam-penyerang"
sid = st.login("brio", old_id=fixated)
assert st.who(fixated) is None and st.who(sid) == "brio" and st.who(None) is None
assert len(sid) >= 32
st.logout(sid)
assert st.who(sid) is None
print("33 HTTP/session: parser mentah + audit cookie + rotasi/invalidasi sesi OK")
