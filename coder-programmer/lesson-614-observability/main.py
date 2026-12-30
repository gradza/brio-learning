import json, uuid
def tangani(path, request_id=None):
    rid = request_id or uuid.uuid4().hex[:8]
    print(json.dumps({"level": "info", "request_id": rid, "msg": "mulai", "path": path}))
    try:
        if path == "/error": raise ValueError("gagal terkontrol")
        hasil = {"ok": True, "path": path}
    except ValueError as e:
        print(json.dumps({"level": "error", "request_id": rid, "msg": str(e), "path": path}))
        return 500, rid
    print(json.dumps({"level": "info", "request_id": rid, "msg": "selesai", "path": path}))
    return 200, rid
s1, r1 = tangani("/produk"); s2, r2 = tangani("/error")
assert (s1, s2) == (200, 500) and r1 != r2
print("614 PASS log JSON terstruktur, request_id sama dalam satu request, beda antar request")
