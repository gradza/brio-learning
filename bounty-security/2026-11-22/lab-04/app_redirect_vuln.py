"""Lab 04 Ronde 2 - API dengan kebocoran data di respons redirect (SENGAJA rentan).
Python stdlib only (http.server). API MILIK SENDIRI, localhost saja.
Pola yang ditiru: PortSwigger Academy, lab "User ID controlled by request
parameter" / pola ?id=wiener -> ?id=carlos -- versi LOKAL, karena lab
PortSwigger butuh browser dan akun PortSwigger. Substitusi ini dicatat jujur
di laporan lesson-04-idor-ronde-2.md.

Perilaku endpoint GET /my-account?id=<id>:
  - id ada            -> HTTP 302, Location: /my-account?id=<id sesi login>,
                         TAPI body tetap berisi data lengkap pemilik <id>.
                         Browser yang mengikuti redirect hanya menampilkan
                         halaman akun sendiri, sehingga kebocoran ini TIDAK
                         terlihat di tampilan browser -- hanya di RAW response.
  - id tidak ada      -> HTTP 404, tanpa redirect, tanpa data.
  - id tidak diisi    -> HTTP 400.
Login disimulasikan via header X-User-Id (seolah sesi login alice).
Data fiktif (example.local, API key demo) -- bukan data asli siapa pun.
"""
import json
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import urlparse, parse_qs

USERS = {
    "alice": {"id": "alice", "username": "alice", "email": "[EMAIL-REDACTED]",
              "api_key": "AK-ALICE-DEMO-1111", "saldo": 150000},
    "carlos": {"id": "carlos", "username": "carlos", "email": "[EMAIL-REDACTED]",
               "api_key": "AK-CARLOS-DEMO-3333", "saldo": 980000},
}


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass  # output bersih

    def _send(self, code, obj, location=None):
        body = json.dumps(obj).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        if location is not None:
            self.send_header("Location", location)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        parsed = urlparse(self.path)
        if parsed.path == "/my-account":
            session_user = self.headers.get("X-User-Id", "")
            qs = parse_qs(parsed.query)
            ids = qs.get("id", [])
            if not ids:
                return self._send(400, {"error": "parameter id wajib diisi"})
            target = ids[0]
            user = USERS.get(target)
            if user is None:
                # id tidak ada: 404, tanpa redirect, tanpa data
                return self._send(404, {"error": "user tidak ditemukan"})
            # BUG (SENGAJA): server me-redirect ke akun sesi sendiri,
            # TAPI body respons tetap berisi data pemilik id yang diminta.
            # Tidak ada cek otorisasi: siapa pun yang login bisa meminta
            # id siapa pun dan datanya ikut terkirim di body 302.
            return self._send(
                302, user,
                location=f"/my-account?id={session_user}",
            )
        return self._send(404, {"error": "rute tidak dikenal"})


if __name__ == "__main__":
    HTTPServer(("127.0.0.1", 8004), Handler).serve_forever()
