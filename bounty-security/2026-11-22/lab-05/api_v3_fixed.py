#!/usr/bin/env python3
"""
LAB LOKAL RONDE 3 — API v3 VERSI DIPERBAIKI (milik sendiri, localhost saja).
Python stdlib SAJA. Port 127.0.0.1:8768. Jalankan: python3 api_v3_fixed.py
Lalu: python3 exploit_ronde3_fixed.py

Perbaikan yang dibuktikan (bukan sekadar ditulis):
  [A] PATCH /api/v1/users/<id> hanya menerima allowlist field sah
      (name, email, phone, address); key lain (role, is_admin,
      password_hash, id) DIABAIKAN — server tidak pernah merge body mentah.
      DTO: respons hanya mengembalikan field yang dibutuhkan klien.
  [B] DELETE /api/v1/admin/users/<id> memeriksa peran pemanggil di server:
      hanya role == "admin" yang boleh; user biasa -> HTTP 403.
  Bonus: PATCH hanya boleh untuk profil sendiri (uid == target), kalau
  bukan -> 403 (menutup BOLA di endpoint yang sama).
"""
import json
from http.server import BaseHTTPRequestHandler, HTTPServer

USERS = {
    101: {"id": 101, "name": "Citra", "email": "[EMAIL-REDACTED]",
          "role": "user", "is_admin": False, "phone": "+62-812-0000-0101",
          "address": "Jl. Melati No. 10, Jakarta (CONTOH)",
          "password_hash": "FAKE-HASH-citra-$2b$12$contoh-bukan-asli"},
    102: {"id": 102, "name": "Dedi", "email": "[EMAIL-REDACTED]",
          "role": "user", "is_admin": False, "phone": "+62-813-0000-0102",
          "address": "Jl. Kenanga No. 22, Bandung (CONTOH)",
          "password_hash": "FAKE-HASH-dedi-$2b$12$contoh-bukan-asli"},
    103: {"id": 103, "name": "Eka", "email": "[EMAIL-REDACTED]",
          "role": "user", "is_admin": False, "phone": "+62-814-0000-0103",
          "address": "Jl. Anggrek No. 5, Surabaya (CONTOH)",
          "password_hash": "FAKE-HASH-eka-$2b$12$contoh-bukan-asli"},
}
TOKENS = {"token-101": 101, "token-102": 102, "token-103": 103}
ALLOWED_PROFILE_FIELDS = {"name", "email", "phone", "address"}

def public_view(u):
    # DTO: hanya field yang dibutuhkan klien; password_hash tidak pernah keluar.
    return {"id": u["id"], "name": u["name"], "email": u["email"],
            "role": u["role"], "is_admin": u["is_admin"],
            "phone": u["phone"], "address": u["address"]}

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
        return TOKENS.get(tok)

    def _read_json(self):
        length = int(self.headers.get("Content-Length") or 0)
        try:
            return json.loads(self.rfile.read(length) or b"{}")
        except json.JSONDecodeError:
            return None

    def do_GET(self):
        uid = self._auth()
        if uid is None:
            return self._send(401, {"error": "unauthorized"})
        parts = self.path.strip("/").split("/")
        if len(parts) == 4 and parts[0] == "api" and parts[1] == "v1" \
                and parts[2] == "users" and parts[3].isdigit():
            target = int(parts[3])
            if target not in USERS:
                return self._send(404, {"error": "not found"})
            return self._send(200, public_view(USERS[target]))
        return self._send(404, {"error": "not found"})

    def do_PATCH(self):
        uid = self._auth()
        if uid is None:
            return self._send(401, {"error": "unauthorized"})
        parts = self.path.strip("/").split("/")
        if len(parts) == 4 and parts[0] == "api" and parts[1] == "v1" \
                and parts[2] == "users" and parts[3].isdigit():
            target = int(parts[3])
            if target not in USERS:
                return self._send(404, {"error": "not found"})
            if uid != target:
                return self._send(403, {"error": "forbidden"})
            data = self._read_json()
            if data is None:
                return self._send(400, {"error": "bad json"})
            # Allowlist: hanya field sah yang diterapkan; sisanya diabaikan.
            for k in ALLOWED_PROFILE_FIELDS:
                if k in data:
                    USERS[target][k] = data[k]
            return self._send(200, public_view(USERS[target]))
        return self._send(404, {"error": "not found"})

    def do_DELETE(self):
        uid = self._auth()
        if uid is None:
            return self._send(401, {"error": "unauthorized"})
        parts = self.path.strip("/").split("/")
        if len(parts) == 5 and parts[0] == "api" and parts[1] == "v1" \
                and parts[2] == "admin" and parts[3] == "users" \
                and parts[4].isdigit():
            # Cek peran di server: hanya admin.
            if USERS[uid]["role"] != "admin":
                return self._send(403, {"error": "forbidden: admin only"})
            target = int(parts[4])
            if target not in USERS:
                return self._send(404, {"error": "not found"})
            del USERS[target]
            return self._send(200, {"deleted": target})
        return self._send(404, {"error": "not found"})

    def log_message(self, *a):
        pass

if __name__ == "__main__":
    HTTPServer(("127.0.0.1", 8768), H).serve_forever()
