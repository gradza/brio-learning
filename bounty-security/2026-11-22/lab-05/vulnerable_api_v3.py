#!/usr/bin/env python3
"""
LAB LOKAL RONDE 3 — API v3 SENGAJA RENTAN (milik sendiri, localhost saja).
Python stdlib SAJA (http.server + json). TIDAK ada framework, TIDAK ada
tool eksternal, TIDAK ada target luar. Jalankan: python3 vulnerable_api_v3.py
Lalu di terminal lain: python3 exploit_ronde3.py
Port: 127.0.0.1:8767 (beda dari ronde 1/2 agar tidak bentrok)

Sudut serang BARU vs ronde 1-2: ronde 1-2 sudah membuktikan PATCH user
jadi admin; ronde 3 mendokumentasikan dulu API update profil (field
mana yang sah diubah user biasa vs field sensitif), lalu membuktikan
eskalasi lewat DUA cara terpisah:
  [A] MASS ASSIGNMENT (fokus ronde 3) — PATCH /api/v1/users/<id> merge
      semua field body, termasuk `role` dan `is_admin` -> user biasa
      jadi admin. Pemetaan: API3:2023 BOPLA.
  [B] BFLA (verifikasi kuis ronde 3, kasus BERBEDA) — DELETE
      /api/v1/admin/users/<id> tidak memeriksa peran pemanggil sama
      sekali -> token user biasa bisa menghapus akun lain. Pemetaan:
      API5:2023 BFLA. Bukan BOLA (bukan soal objek milik siapa) dan
      bukan BOPLA (bukan soal properti objek).

Semua data PALSU (nama/alamat contoh), bukan data orang nyata.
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

# Dokumentasi API update profil (yang dipelajari SEBELUM menyerang):
#   PATCH /api/v1/users/<id>  — body JSON, Auth: Bearer <token>
#   Field yang SAH diubah user biasa (sesuai UI/form profil):
#       name, email, phone, address
#   Field SENSITIF yang TIDAK boleh diubah user biasa (hanya admin/server):
#       role, is_admin, id, password_hash
#   Server rentan: tidak memakai allowlist — semua key body di-merge.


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
            return self._send(200, USERS[target])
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
            data = self._read_json()
            if data is None:
                return self._send(400, {"error": "bad json"})
            # [A] RENTAN: merge SEMUA key body tanpa allowlist,
            #     termasuk role / is_admin / password_hash.
            USERS[target].update(data)
            return self._send(200, USERS[target])
        return self._send(404, {"error": "not found"})

    def do_DELETE(self):
        uid = self._auth()
        if uid is None:
            return self._send(401, {"error": "unauthorized"})
        parts = self.path.strip("/").split("/")
        # DELETE /api/v1/admin/users/<id> — endpoint fungsi admin.
        if len(parts) == 5 and parts[0] == "api" and parts[1] == "v1" \
                and parts[2] == "admin" and parts[3] == "users" \
                and parts[4].isdigit():
            target = int(parts[4])
            if target not in USERS:
                return self._send(404, {"error": "not found"})
            # [B] RENTAN: TIDAK ada cek peran (USERS[uid]["role"] tidak
            #     pernah dibaca). Token user biasa pun bisa menghapus.
            del USERS[target]
            return self._send(200, {"deleted": target})
        return self._send(404, {"error": "not found"})

    def log_message(self, *a):
        pass

if __name__ == "__main__":
    HTTPServer(("127.0.0.1", 8767), H).serve_forever()
