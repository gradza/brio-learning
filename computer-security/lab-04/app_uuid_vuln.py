"""Lab 04 Ronde 3 - API UUID (SENGAJA rentan): ID tidak bisa ditebak, TAPI bocor
lewat halaman publik, dan server TIDAK mengecek kepemilikan.
Python stdlib only (http.server). API MILIK SENDIRI, localhost saja.

Pola yang ditiru: PortSwigger Academy, lab "User ID controlled by request
parameter" (?id=wiener -> ?id=carlos) dan lab "IDOR with unguessable IDs" --
versi LOKAL, karena lab PortSwigger butuh browser dan akun PortSwigger.
Substitusi ini dicatat jujur di lesson-04-idor-ronde-3.md.

ID user di sini UUID (uuid5 deterministik dari email fiktif, supaya run
bisa diulang dengan nilai yang sama):
  wiener: 1b38feec-3004-5774-bd54-5675fcc59817
  carlos: 4eb83d52-b8bf-5444-80fe-b523704c871f
UUID tidak bisa ditebak dengan enumerasi (2^122 kemungkinan), tapi itu
BUKAN pengamanan -- lihat /blog.

Endpoint:
  GET /blog                  (PUBLIK, tanpa login) -- halaman blog; postingan
                             "Tips Keamanan Akun" ditulis carlos; nama penulis
                             menaut ke /my-account?id=<UUID carlos>.
                             <-- SUMBER KEBOCORAN UUID carlos.
  GET /my-account?id=<uuid>  -- butuh login (header X-User-Id = UUID sesi).
                             Tanpa header -> 401 (autentikasi ADA).
                             Dengan sesi apa pun -> 200 + data lengkap pemilik
                             UUID yang diminta, TANPA cek kepemilikan (BUG).
                             UUID tidak ada -> 404.
Login disimulasikan via header X-User-Id (seolah sesi login).
Data fiktif (example.local, API key demo) -- bukan data asli siapa pun.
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
        pass  # output bersih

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
            # HALAMAN PUBLIK -- tidak butuh login. Nama penulis menaut ke
            # /my-account?id=<UUID carlos>: di sinilah UUID carlos bocor.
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
                # Autentikasi ADA: tanpa sesi -> 401, tanpa data apa pun.
                return self._send_json(401, {"error": "login dulu"})
            qs = parse_qs(parsed.query)
            ids = qs.get("id", [])
            if not ids:
                return self._send_json(400, {"error": "parameter id wajib diisi"})
            target = ids[0]
            user = USERS.get(target)
            if user is None:
                return self._send_json(404, {"error": "user tidak ditemukan"})
            # BUG (SENGAJA): autentikasi dicek, OTORISASI tidak.
            # Siapa pun yang login bisa membaca siapa pun bila tahu UUID-nya.
            return self._send_json(200, user)
        return self._send_json(404, {"error": "rute tidak dikenal"})


if __name__ == "__main__":
    HTTPServer(("127.0.0.1", 8005), Handler).serve_forever()
