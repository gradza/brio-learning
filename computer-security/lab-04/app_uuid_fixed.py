"""Lab 04 Ronde 3 - API UUID FIXED: cek kepemilikan berbasis sesi di server.
Sama seperti app_uuid_vuln.py (UUID, /blog publik, /my-account), ditambah:
  - tanpa sesi (tanpa header X-User-Id)          -> 401
  - sesi ada tapi id yang diminta != id sesi      -> 403 (dicek SEBELUM
    memeriksa keberadaan objek, supaya tidak jadi oracle keberadaan)
  - id == id sesi                                 -> 200, data sendiri
UUID tetap dipakai, tapi keamanan TIDAK bergantung pada kerahasiaan UUID.
Python stdlib only. API MILIK SENDIRI, localhost saja.
"""
import json
import uuid
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import urlparse, parse_qs

WIENER_UUID = str(uuid.uuid5(uuid.NAMESPACE_DNS, "[EMAIL-REDACTED]"))
CARLOS_UUID = str(uuid.uuid5(uuid.NAMESPACE_DNS, "[EMAIL-REDACTED]"))

USERS = {
    WIENER_UUID: {"id": WIENER_UUID, "username": "wiener",
                  "email": "[EMAIL-REDACTED]",
                  "api_key": "AK-WIENER-DEMO-4444", "saldo": 120000},
    CARLOS_UUID: {"id": CARLOS_UUID, "username": "carlos",
                  "email": "[EMAIL-REDACTED]",
                  "api_key": "AK-CARLOS-DEMO-3333", "saldo": 980000},
}


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def _send_json(self, code, obj):
        body = json.dumps(obj).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _send_html(self, code, html):
        body = html.encode()
        self.send_response(code)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        parsed = urlparse(self.path)
        if parsed.path == "/blog":
            html = (
                "<html><body><h1>Blog Lab-04</h1>"
                "<article><h2>Tips Keamanan Akun</h2>"
                "<p>Ditulis oleh "
                f'<a href="/my-account?id={CARLOS_UUID}">carlos</a>'
                "</p><p>Jaga API key Anda baik-baik.</p></article>"
                "</body></html>"
            )
            return self._send_html(200, html)
        if parsed.path == "/my-account":
            session_user = self.headers.get("X-User-Id", "")
            if not session_user:
                return self._send_json(401, {"error": "login dulu"})
            qs = parse_qs(parsed.query)
            ids = qs.get("id", [])
            if not ids:
                return self._send_json(400, {"error": "parameter id wajib diisi"})
            target = ids[0]
            # --- CEK OTORISASI (perbaikan): identitas dari SESI server-side,
            # bukan dari parameter client. Bukan milik sesi -> 403, sebelum
            # data apa pun dibaca/dikirim. ---
            if target != session_user:
                return self._send_json(403, {"error": "forbidden: bukan data milikmu"})
            user = USERS.get(target)
            if user is None:
                return self._send_json(404, {"error": "user tidak ditemukan"})
            return self._send_json(200, user)
        return self._send_json(404, {"error": "rute tidak dikenal"})


if __name__ == "__main__":
    HTTPServer(("127.0.0.1", 8005), Handler).serve_forever()
