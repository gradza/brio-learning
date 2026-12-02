"""Lab 04 - API VULNERABLE (sengaja): tanpa cek otorisasi.
Python stdlib only (http.server). API MILIK SENDIRI, localhost saja.
Auth disimulasikan via header X-User-Id (seolah sesi login alice id=1).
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
        pass  # output bersih

    def _send(self, code, obj):
        body = json.dumps(obj).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        # GET /api/users/<id> -- VULNERABLE: tidak ada cek otorisasi sama sekali.
        # Server hanya memeriksa user ADA, bukan apakah peminta BERHAK.
        parts = self.path.strip("/").split("/")
        if len(parts) == 3 and parts[0] == "api" and parts[1] == "users":
            try:
                uid = int(parts[2])
            except ValueError:
                return self._send(400, {"error": "id harus angka"})
            user = USERS.get(uid)
            if user is None:
                return self._send(404, {"error": "user tidak ditemukan"})
            return self._send(200, user)  # <-- BUG: siapa pun yang login bisa baca siapa pun
        return self._send(404, {"error": "rute tidak dikenal"})

if __name__ == "__main__":
    HTTPServer(("127.0.0.1", 8001), Handler).serve_forever()
