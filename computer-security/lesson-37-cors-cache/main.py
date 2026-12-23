"""CORS & cache: refleksi Origin+credentials, cache poisoning/deception, perbaikan (simulasi lokal)."""

ALLOWED = {"https://app.lab"}

def cors_headers_rentan(origin):
    return {"Access-Control-Allow-Origin": origin,                      # refleksi apa pun
            "Access-Control-Allow-Credentials": "true"}

def cors_headers_aman(origin):
    if origin in ALLOWED:
        return {"Access-Control-Allow-Origin": origin,
                "Access-Control-Allow-Credentials": "true", "Vary": "Origin"}
    return {"Vary": "Origin"}                                           # tanpa ACAO: browser memblokir baca

def cors_berbahaya(h):  # kombinasi paling berbahaya menurut kuis pelajaran
    return h.get("Access-Control-Allow-Credentials") == "true" and \
        h.get("Access-Control-Allow-Origin") not in (None, "https://app.lab")

class Cache:
    """Cache bersama dengan key = path saja (header tak terkunci = poisoning)."""
    def __init__(self): self.store = {}
    def get(self, path, headers, origin_fn, private=False):
        if path in self.store: return self.store[path], "HIT"
        resp = origin_fn(path, headers)
        if not private: self.store[path] = resp    # respons privat ikut tersimpan = deception
        return resp, "MISS"

# Ronde 1: Origin jahat + null direfleksikan server rentan, ditolak server aman
for origin in ("https://evil.lab", "null", "https://evil-app.lab"):
    assert cors_berbahaya(cors_headers_rentan(origin))
    assert not cors_berbahaya(cors_headers_aman(origin))
assert cors_headers_aman("https://app.lab")["Access-Control-Allow-Origin"] == "https://app.lab"

# Ronde 2: cache poisoning — X-Forwarded-Host tak masuk key, korban menerima redirect penyerang
c = Cache()
def origin(path, headers):
    host = headers.get("x-forwarded-host", "app.lab")
    return f"302 Location: https://{host}/login"
resp, _ = c.get("/login", {"x-forwarded-host": "evil.lab"}, origin)
victim, hit = c.get("/login", {}, origin)
assert hit == "HIT" and "evil.lab" in victim

# Ronde 3: cache deception + perbaikan (private/no-store tidak disimpan; key ternormalisasi)
c2 = Cache()
priv = lambda p, h: "halaman privat brio: saldo & email"
c2.get("/profil/x.css", {}, priv)                       # cache mengira statis
leak, hit = c2.get("/profil/x.css", {}, priv)
assert hit == "HIT" and "privat" in leak                # bocor tanpa auth
c3 = Cache()
c3.get("/profil/x.css", {}, priv, private=True)         # Cache-Control: private/no-store
_, hit = c3.get("/profil/x.css", {}, priv, private=True)
assert hit == "MISS"
print("37 CORS/cache: refleksi+credentials, poisoning, deception, perbaikan private OK")
