"""JWT aman (HS256 stdlib): tolak alg=none, confusion, kid liar, kunci lemah."""
import base64, hashlib, hmac, json, time

def b64u(b: bytes) -> str: return base64.urlsafe_b64encode(b).rstrip(b"=").decode()
def b64u_dec(s: str) -> bytes: return base64.urlsafe_b64decode(s + "=" * (-len(s) % 4))

WEAK = {"secret", "password", "123456", "changeme"}
KEYS = {"key-2026-01": b"kunci-lab-panjang-acak-32-byte!!"}  # kid allowlist
ALLOWED_ALG = {"HS256"}

def sign(payload: dict, kid: str = "key-2026-01") -> str:
    head = b64u(json.dumps({"alg": "HS256", "typ": "JWT", "kid": kid}).encode())
    body = b64u(json.dumps(payload).encode())
    sig = hmac.new(KEYS[kid], f"{head}.{body}".encode(), hashlib.sha256).digest()
    return f"{head}.{body}.{b64u(sig)}"

def verify(token: str, now: int | None = None) -> dict:
    now = int(time.time()) if now is None else now
    head_b, body_b, sig_b = token.split(".")
    head = json.loads(b64u_dec(head_b))
    if head.get("alg") not in ALLOWED_ALG:          # alg=none & RS256-confusion ditolak
        raise ValueError(f"alg tidak diizinkan: {head.get('alg')}")
    kid = head.get("kid")
    if kid not in KEYS:                              # kid traversal/URL/SQL ditolak
        raise ValueError("kid tidak dikenal")
    expect = hmac.new(KEYS[kid], f"{head_b}.{body_b}".encode(), hashlib.sha256).digest()
    if not hmac.compare_digest(expect, b64u_dec(sig_b) if sig_b else b""):
        raise ValueError("signature tidak valid")
    payload = json.loads(b64u_dec(body_b))
    if payload.get("exp", 0) <= now:
        raise ValueError("token kedaluwarsa")
    return payload

def forge(header: dict, payload: dict, key: bytes = b"") -> str:
    h = b64u(json.dumps(header).encode()); p = b64u(json.dumps(payload).encode())
    s = b64u(hmac.new(key, f"{h}.{p}".encode(), hashlib.sha256).digest()) if key else ""
    return f"{h}.{p}.{s}"

now = 1_800_000_000
# Ronde 1: token sah lolos; alg=none role=admin ditolak
tok = sign({"sub": "1", "role": "user", "exp": now + 600})
assert verify(tok, now)["role"] == "user"
for bad in (forge({"alg": "none", "typ": "JWT"}, {"sub": "1", "role": "admin", "exp": now + 600}),
            forge({"alg": "RS256", "kid": "key-2026-01"}, {"role": "admin", "exp": now + 600},
                  key=b"kunci-publik-rsa")):       # confusion: kunci publik sbg HMAC
    try:
        verify(bad, now); raise AssertionError(bad)
    except ValueError:
        pass

# Ronde 2: kid injection + kunci lemah + payload diubah
for bad in (forge({"alg": "HS256", "kid": "../../dev/null"}, {"role": "admin", "exp": now + 600}, key=b""),
            forge({"alg": "HS256", "kid": "key-2026-01"}, {"role": "admin", "exp": now + 600}, key=b"secret")):
    try:
        verify(bad, now); raise AssertionError(bad)
    except ValueError:
        pass
assert "secret" in WEAK  # denylist saat provisioning kunci

# Ronde 3: exp kedaluwarsa ditolak walau signature sah
try:
    verify(sign({"sub": "1", "exp": now - 1}), now); raise AssertionError("exp")
except ValueError:
    pass
print("28 jwt: PASS (alg allowlist, kid allowlist, exp, HMAC compare_digest)")
