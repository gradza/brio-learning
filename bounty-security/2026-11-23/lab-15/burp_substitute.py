#!/usr/bin/env python3
"""L15 — Substitusi Burp lanjutan di Python (Burp Suite TIDAK terinstal).

Target lab lokal (port 18096, stdlib): /search?q= (refleksi),
/login (POST, sukses/gagal), /token (mengembalikan token Base64),
/profile (peran user vs admin), /admin (cek peran).
- Intruder: Sniper / Battering ram / Pitchfork / Cluster bomb (hitungan
  request dibuktikan, bukan diklaim).
- Decoder: rantai Base64 -> URL -> Hex; + decode token mirip-JWT (base64url).
- Comparer: diff kata-per-kata dua respons (login gagal vs berhasil;
  profil user vs admin).
- Autorize-like: replay request admin dengan sesi user, tandai 200.
- Logger++-like: log request lengkap + waktu.
"""
import base64
import binascii
import difflib
import http.server
import json
import threading
import time
import urllib.parse

import requests

USERS = {"alice": {"pw": "alice123", "role": "user"},
         "carol": {"pw": "carol123", "role": "admin"}}


class H(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def send_response(self, code, message=None):
        self.send_response_only(code, message)
        self.send_header("Date", self.date_time_string())

    def _send(self, code, body, ctype="text/html"):
        if isinstance(body, str):
            body = body.encode()
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        u = urllib.parse.urlparse(self.path)
        q = urllib.parse.parse_qs(u.query)
        if u.path == "/search":
            s = q.get("q", [""])[0]
            self._send(200, f"<html><body><h1>Hasil: {s}</h1><p>{len(s)} karakter</p></body></html>")
        elif u.path == "/token":
            raw = b"user=alice;role=user;exp=2026-12-01"
            token = base64.b64encode(urllib.parse.quote(raw.decode()).encode()).hex()
            self._send(200, json.dumps({"token_hex": token}), "application/json")
        elif u.path == "/jwt":
            import base64 as b64
            def b64u(b):
                return b64.urlsafe_b64encode(b).rstrip(b"=").decode()
            header = b64u(b'{"alg":"HS256","typ":"JWT"}')
            payload = b64u(b'{"sub":"alice","role":"user","exp":1796000000}')
            self._send(200, json.dumps({"jwt": f"{header}.{payload}.SIGNATURE-LAB"}), "application/json")
        elif u.path == "/profile":
            who = q.get("as", ["alice"])[0]
            role = USERS.get(who, {}).get("role", "unknown")
            self._send(200, json.dumps({"user": who, "role": role, "email": f"{who}@lab.local",
                                        "panel_admin": role == "admin"}), "application/json")
        elif u.path == "/admin":
            who = q.get("as", ["alice"])[0]
            if USERS.get(who, {}).get("role") == "admin":
                self._send(200, json.dumps({"panel": "admin", "secret": "FLAG-LAB-ADMIN"}), "application/json")
            else:
                self._send(403, json.dumps({"error": "forbidden"}), "application/json")
        else:
            self._send(404, "not found")

    def do_POST(self):
        u = urllib.parse.urlparse(self.path)
        if u.path == "/login":
            n = int(self.headers.get("Content-Length", 0))
            data = urllib.parse.parse_qs(self.rfile.read(n).decode())
            user, pw = data.get("user", [""])[0], data.get("pw", [""])[0]
            if USERS.get(user, {}).get("pw") == pw:
                self._send(200, f"<html><body>Selamat datang, {user}! <a href=/dashboard>Dashboard</a> "
                                f"Sesi Anda aktif selama 30 menit.</body></html>")
            else:
                self._send(200, "<html><body>Login gagal. Periksa kembali username dan password Anda. "
                                "Sesi Anda tidak dibuat.</body></html>")
        else:
            self._send(404, "not found")


# ---------- Intruder (substitusi) ----------
class Intruder:
    def __init__(self, base):
        self.base = base
        self.log = []  # Logger++-like

    def _req(self, method, path, **kw):
        t0 = time.monotonic()
        r = requests.request(method, self.base + path, timeout=5, **kw)
        dt = (time.monotonic() - t0) * 1000
        self.log.append({"method": method, "path": path, "status": r.status_code,
                         "len": len(r.content), "ms": round(dt, 1)})
        return r

    def sniper(self, path_tpl, payloads):
        """1 posisi, 1 daftar -> len(payloads) request."""
        return [self._req("GET", path_tpl.format(p=urllib.parse.quote(p))) for p in payloads]

    def battering_ram(self, path_tpl_2pos, payloads):
        """1 daftar dipakai di 2 posisi sekaligus -> len(payloads) request."""
        return [self._req("GET", path_tpl_2pos.format(p1=urllib.parse.quote(p), p2=urllib.parse.quote(p)))
                for p in payloads]

    def pitchfork(self, path_tpl_2pos, list1, list2):
        """Dua daftar dipasangkan berurutan -> min(len) request."""
        return [self._req("GET", path_tpl_2pos.format(p1=urllib.parse.quote(a), p2=urllib.parse.quote(b)))
                for a, b in zip(list1, list2)]

    def cluster_bomb(self, path_tpl_2pos, list1, list2):
        """Semua kombinasi -> len1*len2 request."""
        return [self._req("GET", path_tpl_2pos.format(p1=urllib.parse.quote(a), p2=urllib.parse.quote(b)))
                for a in list1 for b in list2]


# ---------- Decoder ----------
def decode_chain(token_hex):
    """Hex -> Base64 -> URL-decoded -> teks (rantai Decoder Burp)."""
    step1 = binascii.unhexlify(token_hex).decode()          # hex -> base64 string
    step2 = base64.b64decode(step1).decode()                # base64 -> url-encoded
    step3 = urllib.parse.unquote(step2)                     # url-decode -> teks
    return {"hex->b64": step1, "b64->urlenc": step2, "url->teks": step3}


def decode_jwt_like(jwt):
    header, payload, sig = jwt.split(".")
    def b64u(s):
        return base64.urlsafe_b64decode(s + "=" * (-len(s) % 4)).decode()
    return {"header": json.loads(b64u(header)), "payload": json.loads(b64u(payload)),
            "signature": sig}


# ---------- Comparer ----------
def comparer(a: str, b: str):
    diff = list(difflib.unified_diff(a.split(), b.split(), lineterm=""))
    changed = [d for d in diff if d.startswith(("+", "-")) and not d.startswith(("+++", "---"))]
    return {"kata_berbeda": len(changed), "diff": changed[:20]}


if __name__ == "__main__":
    srv = http.server.HTTPServer(("127.0.0.1", 18096), H)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    time.sleep(0.5)
    B = "http://127.0.0.1:18096"
    intr = Intruder(B)
    try:
        print("== RONDE 1: Sniper + Decoder + Comparer login ==")
        payloads = ["test", "<script>alert(1)</script>", "' OR '1'='1", "{{7*7}}", "../../../../etc/passwd"]
        res = intr.sniper("/search?q={p}", payloads)
        print(f"  Sniper: {len(payloads)} payload -> {len(res)} request; status: {[r.status_code for r in res]}")
        print(f"  panjang respons bervariasi dengan payload: {[len(r.content) for r in res]}")
        assert len(res) == 5
        tok = requests.get(B + "/token", timeout=5).json()["token_hex"]
        dec = decode_chain(tok)
        print(f"  Decoder token: {dec}")
        assert dec["url->teks"] == "user=alice;role=user;exp=2026-12-01"
        fail = requests.post(B + "/login", data={"user": "alice", "pw": "salah"}, timeout=5).text
        ok = requests.post(B + "/login", data={"user": "alice", "pw": "alice123"}, timeout=5).text
        cmp_login = comparer(fail, ok)
        print(f"  Comparer login gagal vs berhasil: {cmp_login['kata_berbeda']} kata berbeda")
        for d in cmp_login["diff"]:
            print(f"    {d}")
        assert cmp_login["kata_berbeda"] >= 3

        print("== RONDE 2: Pitchfork vs Cluster bomb vs Battering ram + Autorize-like ==")
        l1 = ["alice", "bob", "carol"]
        l2 = ["alice123", "salah", "carol123"]
        n_pitch = len(intr.pitchfork("/search?q={p1}&x={p2}", l1, l2))
        n_cluster = len(intr.cluster_bomb("/search?q={p1}&x={p2}", l1, l2))
        n_ram = len(intr.battering_ram("/search?q={p1}&x={p2}", l1))
        print(f"  Pitchfork 3x3 -> {n_pitch} request (berpasangan); Cluster bomb 3x3 -> {n_cluster} (semua kombinasi); Battering ram -> {n_ram}")
        assert (n_pitch, n_cluster, n_ram) == (3, 9, 3)
        print("  Autorize-like: replay /admin sebagai alice (user) vs carol (admin)")
        for who in ("alice", "carol"):
            r = requests.get(B + f"/admin?as={who}", timeout=5)
            print(f"    /admin?as={who}: {r.status_code} {'*** CELAH bila 200 untuk user ***' if who == 'alice' and r.status_code == 200 else ''}")
        assert requests.get(B + "/admin?as=alice", timeout=5).status_code == 403
        assert requests.get(B + "/admin?as=carol", timeout=5).status_code == 200

        print("== RONDE 3: decode JWT-like + Comparer profil + Logger++ ==")
        jwt = requests.get(B + "/jwt", timeout=5).json()["jwt"]
        print(f"  JWT-like decode: {decode_jwt_like(jwt)}")
        assert decode_jwt_like(jwt)["payload"]["role"] == "user"
        prof_u = requests.get(B + "/profile?as=alice", timeout=5).text
        prof_a = requests.get(B + "/profile?as=carol", timeout=5).text
        cmp_prof = comparer(prof_u, prof_a)
        print(f"  Comparer profil user vs admin: {cmp_prof['kata_berbeda']} kata berbeda")
        for d in cmp_prof["diff"]:
            print(f"    {d}")
        print(f"  Logger++: {len(intr.log)} request tercatat; total {sum(x['ms'] for x in intr.log):.1f} ms; "
              f"rata-rata {sum(x['ms'] for x in intr.log)/len(intr.log):.1f} ms/req")
        for row in intr.log[:6]:
            print(f"    {row}")
        print("== selesai, exit 0 ==")
    finally:
        srv.shutdown()
        print("server dimatikan")
