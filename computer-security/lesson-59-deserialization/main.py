"""Insecure deserialization: simulasi gadget chain vs loader aman (JSON+skema+HMAC). Lab lokal."""
import hashlib, hmac, json

# --- Simulasi rentan: format serial membawa instruksi kelas/metode (dict, bukan pickle asli) ---
GADGETS = {  # kelas yang sudah ada di "aplikasi lab" dan metode magisnya
    "CacheItem": lambda ctx: ctx.update(langkah=ctx.get("langkah", []) + ["__wakeup"]),
    "FileWriter": lambda ctx: ctx.update(langkah=ctx["langkah"] + ["tulis_file"]),
    "ShellRunner": lambda ctx: ctx.update(langkah=ctx["langkah"] + ["EKSEKUSI_PERINTAH"]),
}

def deserialize_rentan(payload):
    """Meniru unserialize: kelas dari payload dibuat ulang, magic method terpanggil berantai."""
    ctx = {"langkah": []}
    for kelas in payload.get("__chain__", []):
        if kelas in GADGETS:
            GADGETS[kelas](ctx)
    return ctx

# --- Loader aman: JSON data polos + skema ketat + tanda tangan HMAC server ---
KUNCI = b"kunci-rahasia-server-lab"
SKEMA = {"user": str, "role": str}

def muat_aman(raw: bytes, signature: str):
    harap = hmac.new(KUNCI, raw, hashlib.sha256).hexdigest()
    if not hmac.compare_digest(harap, signature):
        raise ValueError("tanda tangan tidak cocok")
    data = json.loads(raw)
    if set(data) != set(SKEMA) or not all(isinstance(data[k], SKEMA[k]) for k in SKEMA):
        raise ValueError("skema dilanggar")
    if data["role"] not in ("user", "admin"):
        raise ValueError("role tidak dikenal")
    return data

def tanda_tangani(data: dict) -> tuple[bytes, str]:
    raw = json.dumps(data, sort_keys=True).encode()
    return raw, hmac.new(KUNCI, raw, hashlib.sha256).hexdigest()

# Ronde 1: gadget chain — payload serial penyerang merangkai kelas yang sudah ada s.d. eksekusi
hasil = deserialize_rentan({"__chain__": ["CacheItem", "FileWriter", "ShellRunner"]})
assert hasil["langkah"] == ["__wakeup", "tulis_file", "EKSEKUSI_PERINTAH"]
assert deserialize_rentan({"user": "brio"})["langkah"] == []  # tanpa chain, tak ada yang terpanggil

# Ronde 2: loader aman menerima data sah bertanda tangan, menolak utak-atik role
raw, sig = tanda_tangani({"user": "brio", "role": "user"})
assert muat_aman(raw, sig) == {"user": "brio", "role": "user"}
raw_jahat = json.dumps({"user": "brio", "role": "admin"}, sort_keys=True).encode()
try:
    muat_aman(raw_jahat, sig); assert False, "role hasil utak-atik harus ditolak"
except ValueError:
    pass

# Ronde 3: field instruksi kelas (__chain__) ditolak skema walau tanda tangan dibuat penyerang
raw_chain, sig_chain = tanda_tangani({"user": "brio", "role": "user", "__chain__": ["ShellRunner"]})
try:
    muat_aman(raw_chain, sig_chain); assert False, "field di luar skema harus ditolak"
except ValueError:
    pass
print("59 deserialization: gadget chain tersimulasi, JSON+skema+HMAC menolak utak-atik & field kelas OK")
