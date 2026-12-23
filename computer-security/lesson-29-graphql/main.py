"""GraphQL aman: introspection off di prod, otorisasi per-field, batas batch/depth."""
USERS = {1: {"id": 1, "name": "Ani", "email": "ani@lab", "isAdmin": False},
         2: {"id": 2, "name": "Budi", "email": "budi@lab", "isAdmin": True}}
FIELD_ROLE = {"id": "public", "name": "public", "email": "self-or-admin", "isAdmin": "admin"}
MAX_BATCH, MAX_DEPTH = 5, 5

def resolve_user(requester: dict, target_id: int, fields: list[str]) -> dict:
    out = {}
    for f in fields:                                   # otorisasi PER-FIELD di resolver
        rule = FIELD_ROLE[f]
        if rule == "admin" and not requester["isAdmin"]:
            out[f] = None; continue
        if rule == "self-or-admin" and not (requester["isAdmin"] or requester["id"] == target_id):
            out[f] = None; continue
        out[f] = USERS[target_id][f]
    return out

def introspect(env: str) -> dict:
    if env == "production":
        raise ValueError("introspection nonaktif di produksi")
    return {"fields": list(FIELD_ROLE)}                # hanya lab/dev

def run_batch(requester, queries: list) -> list:
    if len(queries) > MAX_BATCH:
        raise ValueError(f"batch {len(queries)} > batas {MAX_BATCH} (anti enumerasi/rate-limit bypass)")
    return [resolve_user(requester, tid, fs) for tid, fs in queries]

def check_depth(depth: int) -> bool:
    return depth <= MAX_DEPTH

ani, budi = USERS[1], USERS[2]
# Ronde 1: user biasa tidak bisa baca email/isAdmin orang lain; admin bisa
r = resolve_user(ani, 2, ["id", "name", "email", "isAdmin"])
assert r == {"id": 2, "name": "Budi", "email": None, "isAdmin": None}, r
assert resolve_user(budi, 1, ["email"])["email"] == "ani@lab"
assert resolve_user(ani, 1, ["email"])["email"] == "ani@lab"   # diri sendiri boleh

# Ronde 2: introspection prod ditolak, lab boleh (untuk memetakan skema sendiri)
try:
    introspect("production"); raise AssertionError("introspection prod")
except ValueError:
    pass
assert "email" in introspect("lab")["fields"]

# Ronde 3: batch enumerasi ID dibatasi; depth dibatasi
assert len(run_batch(ani, [(1, ["id"])] * 5)) == 5
try:
    run_batch(ani, [(i, ["email"]) for i in range(100)]); raise AssertionError("batch")
except ValueError:
    pass
assert check_depth(5) and not check_depth(6)
print("29 graphql: PASS (per-field authz, introspection prod off, batch/depth limit)")
