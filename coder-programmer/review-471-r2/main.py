"""471 r2: model bersarang + validasi setara Pydantic (stdlib; fastapi tak tersedia)."""
def validasi_pesanan(p):
    errors = []
    if not isinstance(p.get("nama_pelanggan"), str) or len(p["nama_pelanggan"]) < 3:
        errors.append({"loc": ["body", "nama_pelanggan"], "msg": "min_length 3"})
    items = p.get("items")
    if not isinstance(items, list) or len(items) < 1:
        errors.append({"loc": ["body", "items"], "msg": "min_length 1"})
        items = items if isinstance(items, list) else []
    for i, it in enumerate(items):
        if not isinstance(it.get("nama"), str) or len(it["nama"]) < 1:
            errors.append({"loc": ["body", "items", i, "nama"], "msg": "min_length 1"})
        if not isinstance(it.get("harga"), (int, float)) or it["harga"] <= 0:
            errors.append({"loc": ["body", "items", i, "harga"], "msg": "gt 0"})
        j = it.get("jumlah")
        if isinstance(j, str) and j.isdigit(): j = int(j)  # koersi Pydantic "2"->2
        if not isinstance(j, int) or j < 1:
            errors.append({"loc": ["body", "items", i, "jumlah"], "msg": "ge 1"})
        else:
            it["jumlah"] = j
    if errors:
        return 422, {"detail": errors}
    return 201, {"nama_pelanggan": p["nama_pelanggan"], "items": items,
                 "total_item": sum(i["jumlah"] for i in items),
                 "total_harga": sum(i["harga"] * i["jumlah"] for i in items)}
kode, body = validasi_pesanan({"nama_pelanggan": "Melatix", "items": [
    {"nama": "kopi", "harga": 15000, "jumlah": 2},
    {"nama": "roti", "harga": 10000, "jumlah": "3"}]})
assert kode == 201 and body["total_item"] == 5 and body["total_harga"] == 60000, body
print("valid 201 total_item=5 total_harga=60000 (manual: 2*15000+3*10000)")
for payload, loc in [
    ({"nama_pelanggan": "Melatix", "items": []}, ["body", "items"]),
    ({"nama_pelanggan": "Melatix", "items": [{"nama": "kopi", "harga": 1, "jumlah": 0}]},
     ["body", "items", 0, "jumlah"])]:
    kode, body = validasi_pesanan(payload)
    assert kode == 422 and body["detail"][0]["loc"] == loc, body
    print("422 loc:", loc)
print("471 r2 OK")
