#!/usr/bin/env python3
"""
LAB LOKAL — API SENGAJA RENTAN (milik sendiri, localhost saja).
Python stdlib SAJA (http.server + json). TIDAK ada framework, TIDAK ada
tool eksternal, TIDAK ada target luar. Jalankan: python3 vulnerable_api.py
Lalu di terminal lain: python3 exploit.py
Port: 127.0.0.1:8765

SENGAJA RENTAN (untuk belajar, JANGAN dipakai sebagai contoh produksi):
  [A] BOLA — GET /api/users/<id> tidak memeriksa apakah token milik
      user yang sama dengan <id> yang diminta.
  [B] Mass assignment — PATCH /api/users/<id> menggabungkan SEMUA field
      JSON yang dikirim, termasuk `role` dan `is_admin`.
  [C] Excessive data exposure — GET mengembalikan SELURUH record user,
      termasuk `password_hash` dan `ssn` (KTP) yang tidak dibutuhkan klien.
"""
import json
from http.server import BaseHTTPRequestHandler, HTTPServer

USERS = {
    1: {"id": 1, "name": "Alice", "email": "[EMAIL-REDACTED]",
        "role": "user", "is_admin": False, "balance": 150000,
        "password_hash": "FAKE-HASH-alice-$2b$12$contoh-bukan-asli",
        "ssn": "3171010101900001"},
    2: {"id": 2, "name": "Bob", "email": "[EMAIL-REDACTED]",
        "role": "user", "is_admin": False, "balance": 275000,
        "password_hash": "FAKE-HASH-bob-$2b$12$contoh-bukan-asli",
        "ssn": "3171010202900002"},
}
# Token demo (bukan token sungguhan): token -> user_id
TOKENS = {"alice-token": 1, "bob-token": 2}

class H(BaseHTTPRequestHandler):
    def _send(self, code, obj):
        body = json.dumps(obj).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _auth(self):
        tok = (self.headers.get("Authorization") or "").removeprefix("Bearer ").strip()
        return TOKENS.get(tok)  # None bila token tidak dikenal

    def do_GET(self):
        uid = self._auth()
        if uid is None:
            return self._send(401, {"error": "unauthorized"})
        parts = self.path.strip("/").split("/")
        # GET /api/users/<id>
        if len(parts) == 3 and parts[0] == "api" and parts[1] == "users" and parts[2].isdigit():
            target = int(parts[2])
            if target not in USERS:
                return self._send(404, {"error": "not found"})
            # [A] TIDAK ada cek kepemilikan: uid boleh != target  -> BOLA
            # [C] Mengembalikan SELURUH dict, termasuk password_hash & ssn
            return self._send(200, USERS[target])
        return self._send(404, {"error": "not found"})

    def do_PATCH(self):
        uid = self._auth()
        if uid is None:
            return self._send(401, {"error": "unauthorized"})
        parts = self.path.strip("/").split("/")
        if len(parts) == 3 and parts[0] == "api" and parts[1] == "users" and parts[2].isdigit():
            target = int(parts[2])
            if target not in USERS:
                return self._send(404, {"error": "not found"})
            length = int(self.headers.get("Content-Length") or 0)
            try:
                data = json.loads(self.rfile.read(length) or b"{}")
            except json.JSONDecodeError:
                return self._send(400, {"error": "bad json"})
            # [A] lagi: tidak ada cek kepemilikan. [B] mass assignment:
            # semua key dari body langsung di-merge, termasuk role/is_admin.
            USERS[target].update(data)
            return self._send(200, USERS[target])
        return self._send(404, {"error": "not found"})

    def log_message(self, *a):  # diamkan log akses bawaan
        pass

if __name__ == "__main__":
    HTTPServer(("127.0.0.1", 8765), H).serve_forever()
