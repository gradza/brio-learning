"""Lab 01 Ronde 2 — aplikasi auth lokal FIXED (perbaikan).
Python stdlib only. HANYA localhost 127.0.0.1:8012.
Sama persis fiturnya dengan app_vulnerable.py, bedanya SATU hal:

PERBAIKAN — otorisasi server-side:
  * Login membuat session id ACAK (secrets.token_urlsafe) yang disimpan
    di dict SESSIONS di server: sid -> username. Cookie hanya berisi
    sid yang opaque, bertanda HttpOnly — TIDAK ada lagi cookie `role`.
  * Setiap request /dashboard dan /admin mengambil role dari USERS di
    server berdasarkan username di sesi — bukan dari apa pun yang
    dikirim klien. Cookie yang diubah-ubah klien tidak berpengaruh:
    sid yang tidak dikenal = tidak login; sid milik alice = role user.
  * /admin menolak non-admin dengan 403.
  * Logout menghapus sesi di server (sid tidak bisa dipakai lagi).
  * Token reset tetap acak, sekali pakai, kedaluwarsa 15 menit
    (sama seperti versi vulnerable — itu sudah benar).

Yang TIDAK diubah: alur login, dashboard, lupa-password/reset.
"""
import hashlib
import secrets
import time
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs, urlparse

USERS = {
    "alice": {"pw": hashlib.sha256(b"alice123").hexdigest(), "role": "user",
              "email": "[EMAIL-REDACTED]", "saldo": 150000},
    "bob": {"pw": hashlib.sha256(b"bob123").hexdigest(), "role": "user",
            "email": "[EMAIL-REDACTED]", "saldo": 2750000},
    "admin": {"pw": hashlib.sha256(b"admin123").hexdigest(), "role": "admin",
              "email": "[EMAIL-REDACTED]", "saldo": 0},
}
SESSIONS = {}      # sid -> username (server-side, satu-satunya sumber role)
RESET_TOKENS = {}  # token -> (username, expiry), sekali pakai
ADMIN_SECRET = "AK-ADMIN-DEMO-9999 (data demo lokal, bukan kunci nyata)"


def _html(title, body):
    return (f"<!doctype html><html><body><h1>{title}</h1>{body}"
            f"<p><a href='/'>Beranda</a></p></body></html>").encode()


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def _send(self, code, body, headers=None):
        self.send_response(code)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        for k, v in (headers or []):
            self.send_header(k, v)
        self.end_headers()
        self.wfile.write(body)

    def _cookies(self):
        out = {}
        for part in self.headers.get("Cookie", "").split(";"):
            if "=" in part:
                k, v = part.strip().split("=", 1)
                out[k] = v
        return out

    def _current_user(self):
        """Username dari sesi server-side; None bila sid tak dikenal."""
        sid = self._cookies().get("sid", "")
        return SESSIONS.get(sid)

    def _body(self):
        n = int(self.headers.get("Content-Length") or 0)
        return parse_qs(self.rfile.read(n).decode())

    def do_GET(self):
        path = urlparse(self.path).path
        if path == "/":
            self._send(200, _html("Acme Lab — Auth Demo (FIXED)",
                "<p>Akun demo: alice/alice123 (user), bob/bob123 (user), "
                "admin/admin123 (admin).</p>"
                "<p><a href='/login'>Login</a> | <a href='/dashboard'>Dashboard</a> | "
                "<a href='/admin'>Admin</a> | <a href='/forgot'>Lupa password</a> | "
                "<a href='/logout'>Logout</a></p>"))
        elif path == "/login":
            self._send(200, _html("Login",
                "<form method='post' action='/login'>User: <input name='u'> "
                "Pass: <input type='password' name='p'> "
                "<button>Login</button></form>"))
        elif path == "/dashboard":
            user = self._current_user()
            if not user:
                return self._send(401, _html("401", "<p>Belum login.</p>"))
            self._send(200, _html("Dashboard",
                f"<p>Halo <b>{user}</b> — role (dari server): "
                f"<b>{USERS[user]['role']}</b></p>"
                f"<p>Saldo demo: Rp{USERS[user]['saldo']:,}</p>"))
        elif path == "/admin":
            # PERBAIKAN: role dibaca dari USERS di server via sesi — cookie
            # `role=admin` dari klien diabaikan total (tidak pernah dibaca).
            user = self._current_user()
            if user and USERS[user]["role"] == "admin":
                self._send(200, _html("Panel Admin",
                    f"<p>RAHASIA ADMIN (demo): {ADMIN_SECRET}</p>"
                    "<p>Daftar pengguna demo: alice, bob, admin.</p>"))
            else:
                self._send(403, _html("403", "<p>Akses ditolak: bukan admin.</p>"))
        elif path == "/logout":
            sid = self._cookies().get("sid", "")
            SESSIONS.pop(sid, None)
            self._send(200, _html("Logout", "<p>Sesi dihapus di server.</p>"),
                       [("Set-Cookie", "sid=; Path=/; Max-Age=0")])
        elif path == "/forgot":
            self._send(200, _html("Lupa password",
                "<form method='post' action='/forgot'>User: <input name='u'> "
                "<button>Kirim token reset (ditampilkan di layar — demo lokal)</button></form>"))
        elif path == "/reset":
            token = parse_qs(urlparse(self.path).query).get("token", [""])[0]
            if token in RESET_TOKENS:
                self._send(200, _html("Reset password",
                    f"<form method='post' action='/reset'>"
                    f"<input type='hidden' name='token' value='{token}'>"
                    "Password baru: <input type='password' name='p'> "
                    "<button>Reset</button></form>"))
            else:
                self._send(400, _html("400", "<p>Token tidak valid / sudah dipakai / kedaluwarsa.</p>"))
        else:
            self._send(404, _html("404", "<p>Rute tidak dikenal.</p>"))

    def do_POST(self):
        path = urlparse(self.path).path
        form = self._body()
        if path == "/login":
            u = form.get("u", [""])[0]
            p = form.get("p", [""])[0]
            user = USERS.get(u)
            if user and user["pw"] == hashlib.sha256(p.encode()).hexdigest():
                sid = secrets.token_urlsafe(32)
                SESSIONS[sid] = u
                self._send(200, _html("Login berhasil",
                    f"<p>Login sebagai {u} (role server-side: {user['role']}).</p>"),
                    [("Set-Cookie", f"sid={sid}; Path=/; HttpOnly")])
                return
            return self._send(401, _html("401", "<p>Username/password salah.</p>"))
        if path == "/forgot":
            u = form.get("u", [""])[0]
            if u not in USERS:
                return self._send(200, _html("OK",
                    "<p>Bila akun ada, token reset dibuat (demo: ditampilkan).</p>"))
            token = secrets.token_urlsafe(24)
            RESET_TOKENS[token] = (u, time.time() + 900)
            return self._send(200, _html("Token reset (demo lokal)",
                f"<p>Token untuk {u}: <code>{token}</code></p>"
                f"<p><a href='/reset?token={token}'>Buka halaman reset</a></p>"))
        if path == "/reset":
            token = form.get("token", [""])[0]
            p = form.get("p", [""])[0]
            rec = RESET_TOKENS.pop(token, None)
            if not rec or rec[1] < time.time() or not p:
                return self._send(400, _html("400",
                    "<p>Token tidak valid / sudah dipakai / kedaluwarsa.</p>"))
            USERS[rec[0]]["pw"] = hashlib.sha256(p.encode()).hexdigest()
            return self._send(200, _html("Berhasil",
                f"<p>Password {rec[0]} berhasil direset.</p>"))
        self._send(404, _html("404", "<p>Rute tidak dikenal.</p>"))


if __name__ == "__main__":
    print("FIXED auth lab di http://127.0.0.1:8012 (localhost saja)")
    HTTPServer(("127.0.0.1", 8012), Handler).serve_forever()
