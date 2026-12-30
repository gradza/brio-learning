diproses = set()
def handler(event):
    eid = event.get("id"); payload = event.get("payload")
    if not eid: return {"status": 400, "msg": "id event wajib"}
    if not payload: return {"status": 400, "msg": "payload kosong"}
    if eid in diproses: return {"status": 200, "msg": "duplikat, dilewati"}  # idempotent
    diproses.add(eid)
    return {"status": 200, "msg": f"diproses {eid}"}
assert handler({})["status"] == 400
assert handler({"id": "e1", "payload": {}})["status"] == 400
assert handler({"id": "e1", "payload": {"x": 1}})["msg"].startswith("diproses")
assert "duplikat" in handler({"id": "e1", "payload": {"x": 1}})["msg"]
print("620 PASS handler webhook validasi + idempotensi ID event")
