"""517 r3 Red vs Blue PATCH /profil - allowlist DTO, validasi, parameterized query."""
import sqlite3

db = sqlite3.connect(":memory:")
db.row_factory = sqlite3.Row
db.execute("CREATE TABLE users(id INTEGER PRIMARY KEY, nama TEXT, email TEXT, role TEXT, is_admin INTEGER, harga INTEGER)")
db.executemany("INSERT INTO users VALUES(?,?,?,?,?,?)", [
    (1, "Ani", "[EMAIL-REDACTED]", "user", 0, 100000),
    (2, "Budi", "[EMAIL-REDACTED]", "user", 0, 100000),
])
db.commit()

ALLOW = {"nama": str, "email": str}  # DTO allowlist: role/isAdmin/harga TIDAK ada

def patch_profil(auth_user_id, target_id, payload):
    """Return (status, body). 400 generik tanpa bocor detail DB."""
    if auth_user_id is None:
        return 401, {"error": "unauthorized"}
    if auth_user_id != target_id:
        return 403, {"error": "forbidden"}
    if not isinstance(payload, dict) or not payload:
        return 400, {"error": "invalid request"}
    # Serangan field terlarang / tak dikenal -> tolak (jangan diam-diam abaikan? tolak lebih jelas)
    if set(payload) - set(ALLOW):
        return 400, {"error": "invalid request"}
    for k, v in payload.items():
        if not isinstance(v, ALLOW[k]) or isinstance(v, bool):
            return 400, {"error": "invalid request"}
        if k == "nama" and not (1 <= len(v.strip()) <= 50):
            return 400, {"error": "invalid request"}
        if k == "email" and ("@" not in v or len(v) > 100):
            return 400, {"error": "invalid request"}
    # parameterized: nama kolom dari allowlist tetap, nilai selalu parameter ?
    cols = list(payload)
    sql = "UPDATE users SET " + ", ".join(f"{c}=?" for c in cols) + " WHERE id=?"
    try:
        db.execute(sql, [payload[c] for c in cols] + [target_id]); db.commit()
    except sqlite3.Error:
        return 400, {"error": "invalid request"}  # tanpa detail DB
    row = db.execute("SELECT id,nama,email,role FROM users WHERE id=?", (target_id,)).fetchone()
    return 200, dict(row)

def filter_users(nama_filter):
    # Parameterized: injection diperlakukan sebagai literal string
    rows = db.execute("SELECT id,nama FROM users WHERE nama=?", (nama_filter,)).fetchall()
    return [dict(r) for r in rows]

def get(uid):
    return dict(db.execute("SELECT * FROM users WHERE id=?", (uid,)).fetchone())

# Test 1 sah berhasil
s, b = patch_profil(1, 1, {"nama": "Ani Baru", "email": "[EMAIL-REDACTED]"})
assert s == 200 and b["nama"] == "Ani Baru", (s, b)
# Test 2 field terlarang tak ubah data (role/isAdmin/harga=0)
before = get(1)
for evil in ({"role": "admin"}, {"isAdmin": True}, {"is_admin": 1}, {"harga": 0}, {"nama": "X", "role": "admin"}):
    s, b = patch_profil(1, 1, evil)
    assert s == 400 and "sqlite" not in str(b).lower() and "table" not in str(b).lower(), (evil, s, b)
    assert get(1) == before, evil
# tipe salah
for evil in ({"nama": 123}, {"email": ["a"]}, {"nama": ""}, {"email": "tanpa-at"}):
    s, _ = patch_profil(1, 1, evil); assert s == 400, evil
assert get(1) == before
# Test 3 injection tak beri data ekstra
assert filter_users("' OR '1'='1") == []
assert filter_users("Ani Baru' OR '1'='1 --") == []
assert len(filter_users("Ani Baru")) == 1
# Test 4 tanpa hak 401/403
assert patch_profil(None, 1, {"nama": "X"})[0] == 401
assert patch_profil(2, 1, {"nama": "Hacked"})[0] == 403
assert get(1) == before
print("517 PASS: sah 200, terlarang/tipe 400 data utuh, injection 0 baris ekstra, 401/403")
