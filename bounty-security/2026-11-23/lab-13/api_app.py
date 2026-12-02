#!/usr/bin/env python3
"""L13 — Lab REST API lokal (port 18095): BOLA & BFLA.

Token lab (Bearer): token-alice (user 101), token-bob (user 102),
token-admin (admin 103). Semua akun lab milik sendiri.
v1 = rentan, v2 = diperbaiki (cek ownership + peran server-side).

Ronde 1: BOLA GET /api/v1/users/102 + BFLA POST /api/v1/admin/users/102/promote.
Ronde 2: asimetri metode — GET /api/v1/users/102 di v2 AMAN tapi
  DELETE /api/v1/users/102 tetap rentan; BOLA via ID di BODY
  POST /api/v1/orders {"user_id": 102}.
Ronde 3: kebocoran lewat LIST — GET /api/v1/orders?user_id=102 mengembalikan
  pesanan orang lain; + cek ID berurutan vs UUID (v1 pakai id integer
  berurutan -> mudah ditebak; v2 pakai UUID yang tetap dicek ownership-nya).
"""
import http.server
import json
import threading
import urllib.parse
import uuid

TOKENS = {"token-alice": {"id": 101, "name": "alice", "role": "user"},
          "token-bob": {"id": 102, "name": "bob", "role": "user"},
          "token-admin": {"id": 103, "name": "carol", "role": "admin"}}
USERS = {101: {"id": 101, "name": "alice", "email": "[EMAIL-REDACTED]", "role": "user"},
         102: {"id": 102, "name": "bob", "email": "[EMAIL-REDACTED]", "role": "user"},
         103: {"id": 103, "name": "carol", "email": "[EMAIL-REDACTED]", "role": "admin"}}
ORDERS = {301: {"id": 301, "owner_id": 101, "item": "buku", "total": 50000},
          302: {"id": 302, "owner_id": 102, "item": "laptop", "total": 15000000},
          303: {"id": 303, "owner_id": 102, "item": "mouse", "total": 250000}}
ORDER_UUID = {str(uuid.uuid5(uuid.NAMESPACE_DNS, f"order-{k}")): v for k, v in ORDERS.items()}


class H(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def send_response(self, code, message=None):
        self.send_response_only(code, message)
        self.send_header("Date", self.date_time_string())

    def _send(self, code, obj):
        body = json.dumps(obj).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _auth(self):
        tok = (self.headers.get("Authorization") or "").removeprefix("Bearer ").strip()
        return TOKENS.get(tok)

    def _body(self):
        n = int(self.headers.get("Content-Length", 0))
        return json.loads(self.rfile.read(n) or b"{}")

    def do_GET(self):
        u = urllib.parse.urlparse(self.path)
        q = urllib.parse.parse_qs(u.query)
        me = self._auth()
        if not me:
            return self._send(401, {"error": "unauthorized — token tidak valid"})
        parts = [p for p in u.path.split("/") if p]
        # v1 BOLA: GET /api/v1/users/<id>
        if len(parts) == 4 and parts[:3] == ["api", "v1", "users"]:
            uid = int(parts[3])
            return self._send(200 if uid in USERS else 404, USERS.get(uid, {"error": "not found"}))
        # v2: GET aman (cek ownership / admin)
        if len(parts) == 4 and parts[:3] == ["api", "v2", "users"]:
            uid = int(parts[3])
            if me["id"] != uid and me["role"] != "admin":
                return self._send(403, {"error": "forbidden — bukan objekmu"})
            return self._send(200 if uid in USERS else 404, USERS.get(uid, {"error": "not found"}))
        # v1 LIST leak: GET /api/v1/orders?user_id=<id lain>
        if parts == ["api", "v1", "orders"]:
            uid = int(q.get("user_id", [me["id"]])[0])
            mine = [o for o in ORDERS.values() if o["owner_id"] == uid]
            return self._send(200, {"orders": mine})
        # v2 LIST: user_id diabaikan, selalu milik sendiri (kecuali admin)
        if parts == ["api", "v2", "orders"]:
            uid = me["id"] if me["role"] != "admin" else int(q.get("user_id", [me["id"]])[0])
            mine = [o for o in ORDERS.values() if o["owner_id"] == uid]
            return self._send(200, {"orders": mine})
        # v2 UUID endpoint: tetap dicek ownership meski ID tak tertebak
        if len(parts) == 4 and parts[:3] == ["api", "v2", "orders"]:
            order = ORDER_UUID.get(parts[3])
            if not order:
                return self._send(404, {"error": "not found"})
            if order["owner_id"] != me["id"] and me["role"] != "admin":
                return self._send(403, {"error": "forbidden — bukan pesananmu"})
            return self._send(200, order)
        return self._send(404, {"error": "not found"})

    def do_DELETE(self):
        u = urllib.parse.urlparse(self.path)
        me = self._auth()
        if not me:
            return self._send(401, {"error": "unauthorized"})
        parts = [p for p in u.path.split("/") if p]
        # Ronde 2: v1 DELETE rentan (v2 GET sudah aman, tapi DELETE lupa diperbaiki
        # di v1 — asimetri metode). v2 DELETE dicek.
        if len(parts) == 4 and parts[:3] == ["api", "v1", "users"]:
            uid = int(parts[3])
            if uid in USERS:
                del USERS[uid]
                return self._send(200, {"deleted": uid, "catatan": "v1 DELETE tanpa cek ownership"})
            return self._send(404, {"error": "not found"})
        if len(parts) == 4 and parts[:3] == ["api", "v2", "users"]:
            uid = int(parts[3])
            if me["id"] != uid and me["role"] != "admin":
                return self._send(403, {"error": "forbidden"})
            if uid in USERS:
                del USERS[uid]
                return self._send(200, {"deleted": uid})
            return self._send(404, {"error": "not found"})
        return self._send(404, {"error": "not found"})

    def do_POST(self):
        u = urllib.parse.urlparse(self.path)
        me = self._auth()
        if not me:
            return self._send(401, {"error": "unauthorized"})
        parts = [p for p in u.path.split("/") if p]
        data = self._body()
        # v1 BFLA: POST /api/v1/admin/users/<id>/promote tanpa cek peran
        if len(parts) == 6 and parts[:3] == ["api", "v1", "admin"] and parts[3] == "users" and parts[5] == "promote":
            uid = int(parts[4])
            if uid in USERS:
                USERS[uid]["role"] = "admin"
                return self._send(200, {"promoted": uid, "by": me["name"], "catatan": "v1 BFLA: peran tidak dicek"})
            return self._send(404, {"error": "not found"})
        # v2 BFLA fixed
        if len(parts) == 6 and parts[:3] == ["api", "v2", "admin"] and parts[3] == "users" and parts[5] == "promote":
            if me["role"] != "admin":
                return self._send(403, {"error": "forbidden — fungsi admin"})
            uid = int(parts[4])
            if uid in USERS:
                USERS[uid]["role"] = "admin"
                return self._send(200, {"promoted": uid, "by": me["name"]})
            return self._send(404, {"error": "not found"})
        # v1 BOLA via body: POST /api/v1/orders {"user_id": 102}
        if parts == ["api", "v1", "orders"]:
            uid = data.get("user_id", me["id"])
            mine = [o for o in ORDERS.values() if o["owner_id"] == uid]
            return self._send(200, {"orders": mine, "catatan": "v1: user_id body dipercaya"})
        # v2: user_id body diabaikan
        if parts == ["api", "v2", "orders"]:
            mine = [o for o in ORDERS.values() if o["owner_id"] == me["id"]]
            return self._send(200, {"orders": mine, "catatan": "v2: user_id body DIABAIKAN"})
        return self._send(404, {"error": "not found"})


if __name__ == "__main__":
    srv = http.server.HTTPServer(("127.0.0.1", 18095), H)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    import time
    print("Lab API di 127.0.0.1:18095")
    try:
        while True:
            time.sleep(3600)
    except KeyboardInterrupt:
        pass
