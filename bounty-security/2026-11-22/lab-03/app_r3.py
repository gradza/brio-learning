#!/usr/bin/env python3
"""
LAB-03 RONDE 3 — Aplikasi TOKO RENTAN + endpoint BLIND BOOLEAN (sengaja rentan)
Bounty-Security Hari-1, Lesson 3, Ronde 3: blind boolean-based SQL injection
dengan conditional responses ("Welcome back").

ATURAN: aplikasi + database ini MILIK SENDIRI, hanya jalan di localhost
(127.0.0.1:8767). TIDAK ADA target luar yang disentuh.
Port 8767 supaya tidak bentrok dengan ronde 1 (8765) dan ronde 2 (8766).

Endpoint baru ronde 3:
  GET /blind-bool?q=... — RENTAN tapi BLIND BOOLEAN: query sama rentannya
      (konkatenasi string), TAPI respons TIDAK menampilkan data produk
      maupun error DB. Satu-satunya sinyal: pesan "Welcome back" MUNCUL
      bila query mengembalikan >= 1 baris, HILANG bila 0 baris.
      Ini padanan lokal dari lab PortSwigger "Blind SQL injection with
      conditional responses" (cookie TrackingId -> "Welcome back").
      Error DB DITELAN (except: pass) -> tidak ada HTTP 500, tidak ada
      pesan error. Status selalu HTTP 200.
  GET /blind-bool-aman?q=... — PEMBANDING AMAN: query berparameter +
      logika Welcome-back yang sama; payload injeksi menjadi string
      pencarian biasa (LIKE '%...%' tidak cocok -> tidak ada Welcome back,
      kecuali q normal yang memang cocok dengan nama produk).
  GET /blind?q=... — dibawa dari ronde 2 (buta total, respons byte-identik)
      supaya perbandingan boolean vs time-based bisa diukur di server
      dan DB yang SAMA.
  GET /blind-aman?q=... — pembanding ronde 2.

  --- TAMBAHAN Lesson 7 Ronde 3 (2026-11-22, Bounty-Security Lesson 7) ---
  Mode cookie di /blind-bool dan /blind-bool-aman: bila request membawa
  cookie TrackingId, oracle memakai cookie itu (persis PortSwigger:
  SELECT username FROM tracking WHERE tracking_id = '<TrackingId>') — tabel
  tracking di-seed dengan ('abc123','wiener'). Bila TIDAK ada cookie
  TrackingId, perilaku q-mode ronde 3 Lesson 3 TIDAK BERUBAH (semua
  assert exploit_r3.py tetap berlaku; diverifikasi ulang setelah edit).
  POST /api/profile + GET /api/admin — lab mini KUIS Lesson 7 Ronde 3
  (role user->admin hanya mengubah tampilan, bukan otorisasi server).

Database: SQLite lab.db (dibuat ulang tiap start), users dummy:
  administrator:s3cure-admin-99 (target ekstraksi), wiener, carlos.
"""
import os
import sqlite3
import time
import json
import urllib.parse
from http.server import BaseHTTPRequestHandler, HTTPServer

HOST = "127.0.0.1"
PORT = 8767
DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "lab.db")


def sleep_ms(n):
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
        -- TAMBAHAN Lesson 7 Ronde 3: tabel tracking untuk mode cookie
        -- TrackingId (PortSwigger-faithful). Seed: 'abc123' -> wiener.
        CREATE TABLE tracking (
            tracking_id TEXT PRIMARY KEY, username TEXT);
        INSERT INTO products VALUES
            (1, 'Kopi Arabika', 45000),
            (2, 'Teh Melati', 25000),
            (3, 'Gula Aren', 30000),
            (4, 'Madu Hutan', 85000),
            (5, 'Cokelat Batang', 20000);
        INSERT INTO users VALUES
            (1, 'administrator', 's3cure-admin-99'),
            (2, 'wiener', 'bluecheese'),
            (3, 'carlos', 'montoya');
        INSERT INTO secrets VALUES
            (1, 'api-key-dummy', 'S3cr3t-L4b-2026');
        INSERT INTO tracking VALUES ('abc123', 'wiener');
        """
    )
    con.commit()
    return con


DB = init_db()

# TAMBAHAN Lesson 7 Ronde 3 (lab kuis): role server-side per sesi.
# POST /api/profile TIDAK PERNAH menulis ke sini — itulah inti kuis.
SESSION_ROLES = {}


def _cookies(handler):
    """Parse header Cookie menjadi dict (untuk TrackingId / session)."""
    out = {}
    for part in handler.headers.get("Cookie", "").split(";"):
        part = part.strip()
        if "=" in part:
            k, _, v = part.partition("=")
            out[k.strip()] = v.strip()
    return out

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
    def log_message(self, *args):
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
                        "atau <code>/blind-bool?q=Kopi</code>.</p>" + HTML_FOOT)
            return

        if parsed.path == "/search":
            sql = f"SELECT id, name, price FROM products WHERE name LIKE '%{q}%'"
            try:
                rows = DB.execute(sql).fetchall()
            except Exception as e:
                self._send(500, HTML_HEAD
                           + f"<h2>Database error</h2><pre>{e}</pre>"
                           + f"<p>Query: <code>{sql}</code></p>" + HTML_FOOT)
                return
            body = ("<p><b>Tidak ada produk ditemukan.</b></p>" if not rows
                    else "<ul>" + "".join(
                        f"<li>#{r[0]} — {r[1]} — Rp{r[2]}</li>"
                        for r in rows) + "</ul>")
            self._send(200, HTML_HEAD + body + HTML_FOOT)
            return

        if parsed.path == "/blind":
            # Ronde 2 — buta total, respons byte-identik.
            sql = f"SELECT id, name, price FROM products WHERE name LIKE '%{q}%'"
            try:
                DB.execute(sql).fetchall()
            except Exception:
                pass
            self._send(200, HTML_HEAD + "<p>Pencarian selesai.</p>" + HTML_FOOT)
            return

        if parsed.path == "/blind-aman":
            try:
                DB.execute("SELECT id, name, price FROM products WHERE name LIKE ?",
                           (f"%{q}%",)).fetchall()
            except Exception:
                pass
            self._send(200, HTML_HEAD + "<p>Pencarian selesai.</p>" + HTML_FOOT)
            return

        if parsed.path == "/blind-bool":
            # ===== RONDE 3 — RENTAN, sinyal HANYA "Welcome back" =====
            # Query SAMA rentannya (konkatenasi). Hasil query TIDAK
            # ditampilkan (tidak ada nama produk, tidak ada baris UNION),
            # error DITELAN. Yang ditampilkan hanya:
            #   rows >= 1  -> "<p>Welcome back</p>"
            #   rows == 0 / error -> "<p>Pencarian selesai.</p>"
            # Jadi kondisi injeksi yang benar/salah diterjemahkan menjadi
            # ada/tidak-nya baris -> ada/tidak-nya "Welcome back".
            # --- Mode cookie (Lesson 7 Ronde 3): bila cookie TrackingId
            # ada, oracle memakai cookie itu persis seperti PortSwigger:
            #   SELECT username FROM tracking WHERE tracking_id = '<TrackingId>'
            # Payload kondisional ditulis di nilai cookie, mis:
            #   abc123' AND '1'='1   -> baris ada -> "Welcome back"
            #   abc123' AND '1'='2   -> 0 baris  -> hilang
            # Bila TIDAK ada cookie TrackingId -> mode q ronde 3 Lesson 3
            # (tidak berubah; exploit_r3.py tetap lulus).
            cookies = _cookies(self)
            if "TrackingId" in cookies:
                tracking = cookies["TrackingId"]
                sql = f"SELECT username FROM tracking WHERE tracking_id = '{tracking}'"
                try:
                    rows = DB.execute(sql).fetchall()
                except Exception:
                    rows = []
            else:
                sql = f"SELECT id, name, price FROM products WHERE name LIKE '%{q}%'"
                try:
                    rows = DB.execute(sql).fetchall()
                except Exception:
                    rows = []
            if rows:
                body = "<p>Welcome back</p>"
            else:
                body = "<p>Pencarian selesai.</p>"
            self._send(200, HTML_HEAD + body + HTML_FOOT)
            return

        if parsed.path == "/blind-bool-aman":
            # ===== RONDE 3 — PEMBANDING AMAN (parameterized) =====
            # Mode cookie (Lesson 7 Ronde 3): TrackingId jadi DATA
            # (parameter), bukan kode — payload kondisional tidak pernah
            # cocok dengan tracking_id literal -> tidak ada Welcome back
            # kondisional. Mode q tanpa cookie: sama seperti sebelumnya.
            cookies = _cookies(self)
            if "TrackingId" in cookies:
                try:
                    rows = DB.execute(
                        "SELECT username FROM tracking WHERE tracking_id = ?",
                        (cookies["TrackingId"],)).fetchall()
                except Exception:
                    rows = []
            else:
                try:
                    rows = DB.execute(
                        "SELECT id, name, price FROM products WHERE name LIKE ?",
                        (f"%{q}%",),
                    ).fetchall()
                except Exception:
                    rows = []
            body = ("<p>Welcome back</p>" if rows
                    else "<p>Pencarian selesai.</p>")
            self._send(200, HTML_HEAD + body + HTML_FOOT)
            return

        if parsed.path == "/api/admin":
            # ===== Lab kuis Lesson 7 Ronde 3: pemeriksa otorisasi
            # SERVER-SIDE. Hanya role server-side "admin" yang lolos.
            # POST /api/profile tidak pernah mengubah SESSION_ROLES,
            # jadi sesi lab ini selalu 403 — panel admin yang muncul di
            # respons /api/profile adalah tampilan saja.
            session = _cookies(self).get("session", "anon")
            role = SESSION_ROLES.get(session, "user")
            if role == "admin":
                self._send(200, HTML_HEAD + "<p><b>Panel Admin (server)</b></p>"
                           "<p>Data admin rahasia (dummy).</p>" + HTML_FOOT)
            else:
                self._send(403, HTML_HEAD + "<p>403 — akses admin ditolak "
                           f"(role server-side: {role}).</p>" + HTML_FOOT)
            return

        if parsed.path == "/aman":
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

    def do_POST(self):
        # ===== Lab kuis Lesson 7 Ronde 3: POST /api/profile =====
        # Menerima JSON atau form {"name", "role"}. SENGAJA (lab kuis):
        # respons MENAMPILKAN panel admin bila role yang dikirim =
        # "admin" — TAPI role server-side (SESSION_ROLES) TIDAK berubah.
        # Ini meniru kasus kuis: tampilan berubah, otorisasi belum tentu.
        parsed = urllib.parse.urlparse(self.path)
        if parsed.path != "/api/profile":
            self._send(404, HTML_HEAD + "<p>404 — tidak ada halaman itu.</p>"
                        + HTML_FOOT)
            return
        length = int(self.headers.get("Content-Length") or 0)
        raw = self.rfile.read(length) if length else b""
        ctype = self.headers.get("Content-Type", "")
        data = {}
        try:
            if "application/json" in ctype:
                data = json.loads(raw.decode("utf-8") or "{}")
            else:  # form-urlencoded
                data = {k: v[0] for k, v in
                        urllib.parse.parse_qs(raw.decode("utf-8")).items()}
        except Exception:
            data = {}
        name = str(data.get("name", "wiener"))
        role = str(data.get("role", "user"))
        if role == "admin":
            panel = ("<div id=\"admin-panel\"><h2>Panel Admin</h2>"
                     "<p>Menu admin (tampilan dari parameter role).</p></div>")
        elif role == "user":
            panel = "<p>Profil pengguna biasa.</p>"
        else:
            panel = (f"<p>Role tidak dikenal: {role} — diperlakukan "
                     "sebagai pengguna biasa.</p>")
        body = (f"<h2>Profil: {name}</h2><p>Role (dari request): {role}</p>"
                + panel)
        self._send(200, HTML_HEAD + body + HTML_FOOT)


if __name__ == "__main__":
    print(f"[lab-03] Toko rentan jalan di http://{HOST}:{PORT}/  (Ctrl-C berhenti)")
    print(f"[lab-03] DB: {DB_PATH}  (dibuat ulang tiap start)")
    HTTPServer((HOST, PORT), Handler).serve_forever()
