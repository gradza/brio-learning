"""Lab 04 - API FIXED: cek otorisasi (ownership) sebelum mengembalikan data.
Perbaikan: peminta (header X-User-Id) hanya boleh membaca id-nya sendiri.
Selain itu -> 403. (Deny by default; cek di server, bukan di UI.)
"""
import json
from http.server import BaseHTTPRequestHandler, HTTPServer

USERS = {
    1: {"id": 1, "username": "alice", "email": "[EMAIL-REDACTED]",
        "api_key": "AK-ALICE-DEMO-1111", "saldo": 150000},
    2: {"id": 2, "username": "bob", "email": "[EMAIL-REDACTED]",
        "api_key": "AK-BOB-DEMO-2222", "saldo": 2750000},
}

class Handler(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def _send(self, code, obj):
        body = json.dumps(obj).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        parts = self.path.strip("/").split("/")
        if len(parts) == 3 and parts[0] == "api" and parts[1] == "users":
            try:
                uid = int(parts[2])
            except ValueError:
                return self._send(400, {"error": "id harus angka"})
            # --- CEK OTORISASI (perbaikan) ---
            try:
                caller = int(self.headers.get("X-User-Id", ""))
            except ValueError:
                return self._send(401, {"error": "tidak terautentikasi"})
            if caller != uid:
                return self._send(403, {"error": "forbidden: bukan data milikmu"})
            user = USERS.get(uid)
            if user is None:
                return self._send(404, {"error": "user tidak ditemukan"})
            return self._send(200, user)
        return self._send(404, {"error": "rute tidak dikenal"})

if __name__ == "__main__":
    HTTPServer(("127.0.0.1", 8001), Handler).serve_forever()
