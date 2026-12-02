#!/usr/bin/env python3
"""
LAB-03 — Aplikasi TOKO RENTAN (sengaja dibuat rentan untuk belajar)
Bounty-Security Hari-1, Lesson 3: SQL injection (union / error-based / blind).

ATURAN: aplikasi + database ini MILIK SENDIRI, hanya jalan di localhost
(127.0.0.1:8765). TIDAK ADA target luar yang disentuh.

Kerentanan yang disengaja (jangan ditiru di aplikasi nyata):
  1. Query pencarian dibangun dengan CONCATENASI STRING (f-string) dari
     input pengguna — inilah akar SQL injection (CWE-89).
  2. Pesan error database ditampilkan VERBATIM ke HTTP response (HTTP 500
     berisi str(exception)). Inilah yang memungkinkan error-based SQLi.
  3. Fungsi SQL `sleep_ms(n)` didaftarkan ke SQLite supaya time-based blind
     bisa didemonstrasikan (SQLite tidak punya SLEEP() bawaan — ini
     substitusi lab, dicatat di file studi).

Endpoint:
  GET /                 — halaman muka + petunjuk
  GET /search?q=...     — RENTAN: SELECT id, name, price FROM products
                          WHERE name LIKE '%{q}%'
  GET /aman?q=...       — AMAN (pembanding): query berparameter (?),
                          payload yang sama menjadi string biasa.

Database: SQLite file lab.db (dibuat ulang tiap start), 3 tabel:
  products(id, name, price)   — katalog toko (yang tampil di pencarian)
  users(id, username, password) — kredensial DUMMY (bukan akun nyata)
  secrets(id, label, secret)  — "API key dummy" yang jadi target ekstraksi

Jalankan:  python3 app.py   (lalu buka http://127.0.0.1:8765/)
Berhenti:  Ctrl-C
"""

import os
import sqlite3
import time
import urllib.parse
from http.server import BaseHTTPRequestHandler, HTTPServer

HOST = "127.0.0.1"
PORT = 8765
DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "lab.db")


def sleep_ms(n):
    """Fungsi SQL pengganti SLEEP()/pg_sleep() untuk demo time-based blind.
    SQLite tidak punya fungsi sleep bawaan, jadi lab mendaftarkan ini."""
    time.sleep(n / 1000.0)
    return 0


def init_db():
    if os.path.exists(DB_PATH):
        os.remove(DB_PATH)
    con = sqlite3.connect(DB_PATH)
    con.create_function("sleep_ms", 1, sleep_ms)
    con.executescript(
        """
        CREATE TABLE products (
            id INTEGER PRIMARY KEY, name TEXT, price INTEGER);
        CREATE TABLE users (
            id INTEGER PRIMARY KEY, username TEXT, password TEXT);
        CREATE TABLE secrets (
            id INTEGER PRIMARY KEY, label TEXT, secret TEXT);

        INSERT INTO products VALUES
            (1, 'Kopi Arabika', 45000),
            (2, 'Teh Melati', 25000),
            (3, 'Gula Aren', 30000),
            (4, 'Madu Hutan', 85000),
            (5, 'Cokelat Batang', 20000);

        -- Kredensial DUMMY untuk lab (bukan akun nyata mana pun).
        INSERT INTO users VALUES
            (1, 'administrator', 's3cure-admin-99'),
            (2, 'wiener', 'bluecheese'),
            (3, 'carlos', 'montoya');

        -- "Rahasia" target ekstraksi (nilai dummy, hanya ada di lab ini).
        INSERT INTO secrets VALUES
            (1, 'api-key-dummy', 'S3cr3t-L4b-2026');
        """
    )
    con.commit()
    return con


DB = init_db()

HTML_HEAD = """<!doctype html><html><head><meta charset="utf-8">
<title>Toko Lab — Rentan SQLi (localhost only)</title></head><body>
<h1>Toko Lab (aplikasi latihan, localhost)</h1>
<form action="/search"><input name="q" placeholder="cari produk...">
<button>Cari</button></form>
<p><a href="/aman?q=Kopi">Versi aman (/aman)</a> — query berparameter.</p>
<hr>
"""

HTML_FOOT = """
<hr><p><small>LAB MILIK SENDIRI — hanya 127.0.0.1. Jangan dipakai
menyerang situs mana pun.</small></p></body></html>
"""


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):  # diamkan log akses bawaan
        pass

    def _send(self, code, body, ctype="text/html; charset=utf-8"):
        data = body.encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        qs = urllib.parse.parse_qs(parsed.query)
        q = qs.get("q", [""])[0]

        if parsed.path == "/":
            self._send(200, HTML_HEAD + "<p>Coba: <code>/search?q=Kopi</code> "
                        "atau <code>/search?q=%</code> (semua produk).</p>"
                        + HTML_FOOT)
            return

        if parsed.path == "/search":
            # ===== RENTAN: input ditempel langsung ke string SQL =====
            sql = f"SELECT id, name, price FROM products WHERE name LIKE '%{q}%'"
            try:
                rows = DB.execute(sql).fetchall()
            except Exception as e:
                # ===== RENTAN: error database dibocorkan verbatim =====
                self._send(500, HTML_HEAD
                           + f"<h2>Database error</h2><pre>{e}</pre>"
                           + f"<p>Query: <code>{sql}</code></p>" + HTML_FOOT)
                return
            if not rows:
                body = "<p><b>Tidak ada produk ditemukan.</b></p>"
            else:
                body = "<ul>" + "".join(
                    f"<li>#{r[0]} — {r[1]} — Rp{r[2]}</li>" for r in rows
                ) + "</ul>"
            self._send(200, HTML_HEAD + body + HTML_FOOT)
            return

        if parsed.path == "/aman":
            # ===== AMAN: query berparameter — input jadi DATA, bukan kode ====
            try:
                rows = DB.execute(
                    "SELECT id, name, price FROM products WHERE name LIKE ?",
                    (f"%{q}%",),
                ).fetchall()
            except Exception as e:
                self._send(500, HTML_HEAD + f"<pre>{e}</pre>" + HTML_FOOT)
                return
            body = ("<p><b>Tidak ada produk ditemukan.</b></p>" if not rows
                    else "<ul>" + "".join(
                        f"<li>#{r[0]} — {r[1]} — Rp{r[2]}</li>"
                        for r in rows) + "</ul>")
            self._send(200, HTML_HEAD + body + HTML_FOOT)
            return

        self._send(404, HTML_HEAD + "<p>404 — tidak ada halaman itu.</p>"
                    + HTML_FOOT)


if __name__ == "__main__":
    print(f"[lab-03] Toko rentan jalan di http://{HOST}:{PORT}/  (Ctrl-C berhenti)")
    print(f"[lab-03] DB: {DB_PATH}  (dibuat ulang tiap start)")
    HTTPServer((HOST, PORT), Handler).serve_forever()
