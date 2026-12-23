"""Empat serangan API lokal: sebelum vs sesudah pertahanan berlapis."""

# --- SEBELUM: rentan ---
pengguna = {"id": 1, "nama": "Budi", "email": "[EMAIL-REDACTED]",
            "role": "user", "password_hash": "$2b$hash", "token": "tok-rahasia"}
def patch_rentan(body): pengguna.update(body); return 200, dict(pengguna)
s, r = patch_rentan({"nama": "Budi", "role": "admin"})
print(f"sebelum mass-assignment: {s} role={r['role']} hash_bocor={'password_hash' in r}")
assert r["role"] == "admin"  # serangan berhasil (bukti kerentanan)

# --- SESUDAH: allowlist + respons aman + rate limit + CORS ---
pengguna.update(role="user")
IZIN_UBAH = {"nama", "email"}
def respons_aman(u): return {k: u[k] for k in ("id", "nama", "email")}
def patch_aman(body):
    for k, v in body.items():
        if k in IZIN_UBAH: pengguna[k] = v
    return 200, respons_aman(pengguna)
s, r = patch_aman({"nama": "Budi Baru", "role": "admin", "isAdmin": True})
print(f"sesudah mass-assignment: {s} {r} role_tetap={pengguna['role']}")
assert pengguna["role"] == "user" and "password_hash" not in r and r["nama"] == "Budi Baru"

gagal_login = 0
def login(password_benar):
    global gagal_login
    if gagal_login >= 5: return 429
    if not password_benar:
        gagal_login += 1; return 401
    gagal_login = 0; return 200
hasil = [login(False) for _ in range(10)]
print("10x login salah:", hasil)
assert hasil[:5] == [401]*5 and hasil[5:] == [429]*5
assert login(True) == 429  # masih terkunci dalam jendela; akun uji lain tak terpengaruh di produksi

def cors(origin):
    return {"Access-Control-Allow-Origin": origin} if origin == "https://frontend.contoh.id" else {}
assert cors("https://jahat.example") == {}
assert "Access-Control-Allow-Origin" in cors("https://frontend.contoh.id")
print("133-r2 OK role tak berubah, field sensitif hilang, login berlebih 429, Origin asing tanpa ACAO")
