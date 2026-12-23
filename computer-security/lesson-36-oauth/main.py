"""OAuth 2.0/OIDC: allowlist redirect_uri eksak, state anti-CSRF, PKCE, code sekali pakai (lab lokal)."""
import base64, hashlib, secrets
from urllib.parse import urlparse

REGISTERED = {"https://app.lab/callback"}

def redirect_ok(uri: str) -> bool:
    return uri in REGISTERED            # eksak: prefix/substring/regex longgar = celah

def redirect_longgar(uri: str) -> bool:  # contoh validator rentan (prefix)
    return uri.startswith("https://app.lab")

class AuthServer:
    def __init__(self): self.codes = {}
    def authorize(self, redirect_uri, state, session_state, challenge):
        if not redirect_ok(redirect_uri): raise ValueError("redirect_uri tidak terdaftar")
        if not state or not secrets.compare_digest(state, session_state):
            raise ValueError("state tidak valid (CSRF/login CSRF)")
        code = secrets.token_urlsafe(24)
        self.codes[code] = {"challenge": challenge, "used": False}
        return code
    def exchange(self, code, verifier):
        rec = self.codes.get(code)
        if not rec or rec["used"]: raise ValueError("code tidak dikenal / sudah dipakai")
        digest = base64.urlsafe_b64encode(hashlib.sha256(verifier.encode()).digest()).rstrip(b"=").decode()
        if not secrets.compare_digest(digest, rec["challenge"]):
            raise ValueError("PKCE verifier tidak cocok")
        rec["used"] = True
        return {"access_token": "lab-token", "id_token": "lab-id-token"}

# Ronde 1: variasi redirect jahat lolos validator longgar, ditolak allowlist eksak
for evil in ("https://app.lab.evil.lab/callback", "https://app.lab/[EMAIL-REDACTED]",
             "https://app.lab/callback/../admin", "https://app.lab/callback?next=//evil.lab"):
    assert redirect_longgar(evil) and not redirect_ok(evil), evil
assert redirect_ok("https://app.lab/callback")

# Ronde 2: state hilang/salah ditolak walau redirect benar
srv = AuthServer()
verifier = secrets.token_urlsafe(32)
challenge = base64.urlsafe_b64encode(hashlib.sha256(verifier.encode()).digest()).rstrip(b"=").decode()
for bad_state in (None, "", "tebakan"):
    try:
        srv.authorize("https://app.lab/callback", bad_state, "state-sesi-acak", challenge)
        raise AssertionError(bad_state)
    except ValueError:
        pass

# Ronde 3: alur sah + PKCE; code curian tanpa verifier gagal, code tidak bisa dipakai ulang
code = srv.authorize("https://app.lab/callback", "state-sesi-acak", "state-sesi-acak", challenge)
try:
    srv.exchange(code, "verifier-penyerang"); raise AssertionError
except ValueError:
    pass
assert srv.exchange(code, verifier)["access_token"] == "lab-token"
try:
    srv.exchange(code, verifier); raise AssertionError
except ValueError:
    pass
print("36 OAuth/OIDC: redirect eksak + state + PKCE + code sekali pakai OK")
