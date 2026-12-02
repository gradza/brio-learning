#!/usr/bin/env python3
"""
app.py — Aplikasi lab LOKAL milik sendiri untuk Lesson 07 (Burp Suite).

BUKAN target nyata. HANYA berjalan di 127.0.0.1:18007, dibuat khusus
untuk dipelajari dengan proxy.py / repeater.py / intruder.py di folder ini.
Sengaja dibuat rentan secara sederhana (refleksi tanpa escaping di
/search) supaya efek perubahan request terlihat jelas di respons —
persis seperti yang hunter lihat di Burp Repeater pada lab PortSwigger.

Endpoints:
  GET /                  — indeks + daftar produk
  GET /search?q=...      — cari produk; q direfleksikan apa adanya di HTML
  GET /product?id=...    — detail produk 1..3; id lain -> 404; non-angka -> 400
  GET /my-account?id=... — (Ronde 2) akun pengguna; SENGAJA rentan IDOR:
                           ?id= menentukan data yang tampil, cookie session=
                           hanya ditampilkan, bukan otorisasi. Pengguna:
                           wiener, carlos, administrator; id lain -> 404.

Jalankan:  python3 app.py        (berhenti dengan Ctrl+C)
"""
import html as _html  # noqa: F401  (diimpor sengaja: TIDAK dipakai di /search — itulah kerentanannya)
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, parse_qs

HOST, PORT = "127.0.0.1", 18007

PRODUCTS = [
    {"id": 1, "name": "Jaket Kulit", "price": 1500000},
    {"id": 2, "name": "Jaket Hujan", "price": 250000},
    {"id": 3, "name": "Tas Ransel", "price": 450000},
]

# --- Ronde 2 (2026-11-22): endpoint /my-account untuk lab IDOR ---
# Data PALSU, lokal saja — meniru lab PortSwigger "User ID controlled by
# request parameter" (pengguna wiener / carlos / administrator).
# SENGAJA RENTAN: server memakai ?id= apa adanya dan MENGABAIKAN sesi
# login (cookie session=... hanya ditampilkan, tidak dipakai untuk otorisasi).
# Inilah pola IDOR yang hunter buktikan lewat Repeater.
USERS = {
    "wiener": {"name": "Wiener", "email": "[EMAIL-REDACTED]",
               "api_key": "LAB-KEY-wiener-1111"},
    "carlos": {"name": "Carlos", "email": "[EMAIL-REDACTED]",
               "api_key": "LAB-KEY-carlos-2222"},
    "administrator": {"name": "Administrator", "email": "[EMAIL-REDACTED]",
                      "api_key": "LAB-KEY-admin-9999"},
}


def page(title, body):
    return (
        "<!doctype html><html><head><meta charset=utf-8>"
        f"<title>{title}</title></head><body><h1>{title}</h1>{body}</body></html>"
    ).encode()


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):  # senyapkan log default; proxy yang mencatat
        pass

    def _send(self, code, body: bytes):
        self.send_response(code)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        u = urlparse(self.path)
        q = parse_qs(u.query)
        if u.path == "/":
            items = "".join(
                f"<li><a href='/product?id={p['id']}'>{p['name']}</a> — Rp{p['price']:,}</li>"
                for p in PRODUCTS
            )
            self._send(200, page("Toko Lab (lokal)", f"<ul>{items}</ul>"
                "<form action='/search' method='get'>"
                "<input name='q' placeholder='cari...'><button>Cari</button></form>"))
        elif u.path == "/search":
            term = q.get("q", [""])[0]
            hits = [p for p in PRODUCTS if term.lower() in p["name"].lower()] if term else []
            rows = "".join(f"<li>{p['name']} — Rp{p['price']:,}</li>" for p in hits) or "<li>(tidak ada hasil)</li>"
            # SENGAJA: term direfleksikan TANPA escaping -> reflected XSS di lab lokal.
            # Di aplikasi nyata inilah yang hunter buktikan lewat Repeater,
            # lalu triager minta bukti PoC yang bisa diulang.
            self._send(200, page("Hasil pencarian",
                f"<p>Hasil untuk: <b>{term}</b></p><ul>{rows}</ul>"
                f"<p>{len(hits)} produk ditemukan.</p>"))
        elif u.path == "/my-account":
            # "Login" disimulasikan lewat cookie lokal: session=wiener.
            # Cookie ini HANYA dibaca untuk ditampilkan — otorisasi TIDAK
            # memeriksa apakah ?id= sama dengan pengguna yang login.
            cookie = self.headers.get("Cookie", "")
            session_user = ""
            for part in cookie.split(";"):
                part = part.strip()
                if part.startswith("session="):
                    session_user = part.split("=", 1)[1]
            uid = q.get("id", [session_user or "wiener"])[0]
            user = USERS.get(uid)
            if user is None:
                self._send(404, page("Tidak ditemukan",
                    f"<p>Pengguna id={uid} tidak ada.</p>"))
                return
            self._send(200, page("My Account",
                f"<p>Login sebagai: {session_user or '(tanpa sesi)'}</p>"
                f"<p>Username: {user['name']}</p>"
                f"<p>Email: {user['email']}</p>"
                f"<p>API key: {user['api_key']}</p>"))
        elif u.path == "/product":
            raw = q.get("id", [""])[0]
            if not raw.isdigit():
                self._send(400, page("Bad Request", f"<p>id harus angka, diterima: {raw!r}</p>"))
                return
            pid = int(raw)
            p = next((x for x in PRODUCTS if x["id"] == pid), None)
            if p is None:
                self._send(404, page("Tidak ditemukan", f"<p>Produk id={pid} tidak ada.</p>"))
            else:
                self._send(200, page(p["name"],
                    f"<p>ID: {p['id']}</p><p>Harga: Rp{p['price']:,}</p>"))
        else:
            self._send(404, page("404", "<p>Halaman tidak ada.</p>"))


if __name__ == "__main__":
    print(f"[app] Toko Lab berjalan di http://{HOST}:{PORT}  (lokal saja, Ctrl+C untuk berhenti)")
    ThreadingHTTPServer((HOST, PORT), Handler).serve_forever()
