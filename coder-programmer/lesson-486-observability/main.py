"""486 Observability: log JSON + requestId.
Padanan Express: middleware di sini simulasi handler stdlib (bukan server
jaringan); pola sama: generate/terima requestId, log terstruktur per request."""
import json, uuid

logs = []  # baris log JSON (seperti stdout collector)
def handle(method, path, request_id=None, fail=False):
    rid = request_id or uuid.uuid4().hex[:8]
    status, latency_ms = (500, 42) if fail else (200, 17)
    entry = {"ts": "2026-12-20T13:00:00+07:00", "level": "error" if fail else "info",
             "requestId": rid, "method": method, "path": path,
             "status": status, "latencyMs": latency_ms,
             "msg": "upstream gagal" if fail else "ok"}
    logs.append(json.dumps(entry))
    return status, rid

s1, rid_ok = handle("GET", "/produk")
s2, rid_err = handle("POST", "/pesanan", fail=True)
assert (s1, s2) == (200, 500) and rid_ok != rid_err
# temukan kedua request HANYA via requestId (seperti grep di log collector)
def find(rid):
    hits = [json.loads(l) for l in logs if json.loads(l)["requestId"] == rid]
    assert len(hits) == 1; return hits[0]
assert find(rid_ok)["status"] == 200 and find(rid_err)["msg"] == "upstream gagal"
# metrik dari log yang sama: hitung status + latensi
parsed = [json.loads(l) for l in logs]
by_status = {}
for e in parsed: by_status[e["status"]] = by_status.get(e["status"], 0) + 1
avg_lat = sum(e["latencyMs"] for e in parsed) / len(parsed)
assert by_status == {200: 1, 500: 1} and avg_lat == 29.5
for l in logs: print(l)
print(f"metrik: status={by_status} latensi rata-rata={avg_lat}ms error-rate=50%")
print("OK 486 log JSON + requestId: sukses & gagal ditemukan via requestId saja")
