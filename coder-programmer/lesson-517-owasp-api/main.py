# Lesson 517 - OWASP API Security: otorisasi per objek (anti-IDOR/BOLA),
# validasi input, dan whitelist field yang dikembalikan.
# Handler murni (tanpa framework): terima (method, path, actor, body),
# kembalikan (status, body). actor = pengguna terautentikasi dari token/sesi,
# BUKAN dari parameter request — itulah kunci anti-IDOR.

USERS = {
    1: {"id": 1, "name": "Sari", "email": "[EMAIL-REDACTED]", "role": "user",
        "password_hash": "$2b$12$rahasia-sari", "internal_note": "VIP sejak 2024"},
    2: {"id": 2, "name": "Bimo", "email": "[EMAIL-REDACTED]", "role": "user",
        "password_hash": "$2b$12$rahasia-bimo", "internal_note": "pernah refund"},
    99: {"id": 99, "name": "Admin", "email": "[EMAIL-REDACTED]", "role": "admin",
         "password_hash": "$2b$12$rahasia-admin", "internal_note": "-"},
}
ORDERS = {
    1001: {"id": 1001, "owner_id": 1, "item": "Kopi 1kg", "total": 185000,
           "cost_price": 120000},
    1002: {"id": 1002, "owner_id": 2, "item": "Teh 500g", "total": 75000,
           "cost_price": 40000},
}
SAFE_USER_FIELDS = ("id", "name", "role")          # email pun tidak untuk orang lain
SAFE_ORDER_FIELDS = ("id", "item", "total")        # cost_price tidak pernah keluar
ALLOWED_ROLES = {"user", "admin"}


def public(record, fields):
    return {k: record[k] for k in fields}


def handle(method, path, actor, body=None):
    body = body or {}
    if actor is None:
        return 401, {"error": "belum login"}
    parts = [p for p in path.split("/") if p]

    # GET /users/{id} — diri sendiri atau admin.
    if method == "GET" and len(parts) == 2 and parts[0] == "users":
        uid = int(parts[1]) if parts[1].isdigit() else None
        if uid not in USERS:
            return 404, {"error": "tidak ditemukan"}
        if actor["id"] != uid and actor["role"] != "admin":
            return 403, {"error": "dilarang: bukan data Anda"}  # IDOR ditolak
        return 200, public(USERS[uid], SAFE_USER_FIELDS)

    # GET /orders/{id} — pemilik pesanan atau admin.
    if method == "GET" and len(parts) == 2 and parts[0] == "orders":
        oid = int(parts[1]) if parts[1].isdigit() else None
        if oid not in ORDERS:
            return 404, {"error": "tidak ditemukan"}
        order = ORDERS[oid]
        if order["owner_id"] != actor["id"] and actor["role"] != "admin":
            return 403, {"error": "dilarang: pesanan milik orang lain"}
        return 200, public(order, SAFE_ORDER_FIELDS)

    # POST /users/{id}/role — hanya admin, role harus dari daftar putih.
    if method == "POST" and len(parts) == 3 and parts[0] == "users" and parts[2] == "role":
        if actor["role"] != "admin":
            return 403, {"error": "hanya admin"}
        uid = int(parts[1]) if parts[1].isdigit() else None
        if uid not in USERS:
            return 404, {"error": "tidak ditemukan"}
        role = body.get("role")
        if role not in ALLOWED_ROLES:
            return 422, {"error": f"role harus salah satu dari {sorted(ALLOWED_ROLES)}"}
        USERS[uid]["role"] = role
        return 200, public(USERS[uid], SAFE_USER_FIELDS)

    return 404, {"error": "endpoint tidak ada"}


def main():
    sari, bimo, admin = USERS[1], USERS[2], USERS[99]
    cases = []

    def check(label, got, want_status):
        status, payload = got
        print(f"{label:<52} -> {status} {payload}")
        assert status == want_status, f"{label}: {status} != {want_status}"
        cases.append(label)
        return payload

    check("tanpa login GET /users/1", handle("GET", "/users/1", None), 401)
    own = check("Sari GET /users/1 (diri sendiri)", handle("GET", "/users/1", sari), 200)
    assert set(own) == set(SAFE_USER_FIELDS)
    assert "password_hash" not in own and "internal_note" not in own

    # Inti latihan: Bimo menebak id orang lain (IDOR/BOLA) -> ditolak handler.
    check("Bimo GET /users/1 (IDOR)", handle("GET", "/users/1", bimo), 403)
    check("Bimo GET /orders/1001 (IDOR)", handle("GET", "/orders/1001", bimo), 403)
    check("Sari GET /orders/1001 (miliknya)", handle("GET", "/orders/1001", sari), 200)
    check("Admin GET /orders/1002", handle("GET", "/orders/1002", admin), 200)

    check("Bimo POST /users/2/role=admin (eskalasi)",
          handle("POST", "/users/2/role", bimo, {"role": "admin"}), 403)
    check("Admin POST role='superuser' (tidak valid)",
          handle("POST", "/users/2/role", admin, {"role": "superuser"}), 422)
    check("Admin POST role='user' (valid)",
          handle("POST", "/users/2/role", admin, {"role": "user"}), 200)
    check("Sari GET /users/12345 (tidak ada)", handle("GET", "/users/12345", sari), 404)

    print(f"\nOK lesson 517: {len(cases)} kasus, IDOR ditolak, field sensitif "
          "tidak pernah keluar.")


if __name__ == "__main__":
    main()
