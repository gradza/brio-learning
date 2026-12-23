"""Log terstruktur JSON + correlation ID + redaksi rahasia + metrik sederhana."""
import json, uuid
from collections import Counter

RAHASIA = {"password", "token", "authorization", "api_key"}
log, metrik = [], Counter()

def redact(d):
    return {k: ("***" if k.lower() in RAHASIA else v) for k, v in d.items()}

def tangani(path, headers=None, payload=None):
    rid = (headers or {}).get("x-request-id") or str(uuid.uuid4())
    status = 500 if path == "/error" else 200
    entri = {"level": "error" if status >= 500 else "info", "requestId": rid,
             "path": path, "status": status, "payload": redact(payload or {})}
    log.append(entri); metrik[status] += 1
    print(json.dumps(entri))
    return rid, status

rid1, s1 = tangani("/produk", payload={"token": "rahasia-123", "q": "kopi"})
rid2, s2 = tangani("/error", headers={"x-request-id": "req-uji-1"})
assert (s1, s2) == (200, 500) and rid2 == "req-uji-1"
jejak = [e for e in log if e["requestId"] == rid1]
assert len(jejak) == 1 and jejak[0]["payload"]["token"] == "***"
assert "rahasia-123" not in json.dumps(log), "rahasia bocor ke log!"
print("metrik status:", dict(metrik))
print("438 OK telusuri per requestId, log JSON, token teredaksi")
