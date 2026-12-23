"""Handler serverless idempoten: event valid, kosong, duplikat (retry)."""
import json

sudah_diproses = {}   # idempotency key -> hasil (di produksi: tabel dengan TTL)
pesanan_dibuat = []

def handler(event):
    if not event or "idempotency_key" not in event:
        return {"status": 400, "error": "event kosong / tanpa idempotency_key"}
    kunci = event["idempotency_key"]
    if kunci in sudah_diproses:
        return {"status": 200, "duplikat": True, "hasil": sudah_diproses[kunci]}
    pesanan = {"id": len(pesanan_dibuat) + 1, "item": event.get("item")}
    pesanan_dibuat.append(pesanan)
    sudah_diproses[kunci] = pesanan
    return {"status": 201, "hasil": pesanan}

valid = {"idempotency_key": "evt-001", "item": "kopi"}
r1 = handler(valid)
r2 = handler(valid)          # pengiriman ulang event yang sama
r3 = handler({})             # event kosong
r4 = handler({"idempotency_key": "evt-002", "item": "teh"})
for r in (r1, r2, r3, r4):
    print(json.dumps(r))
assert r1["status"] == 201 and r2.get("duplikat") and r3["status"] == 400
assert len(pesanan_dibuat) == 2, "duplikat tidak boleh membuat pesanan baru"
print("444 OK idempoten: retry aman, event kosong ditolak, 2 pesanan dari 3 event valid")
