#!/usr/bin/env python3
"""L12 — Lab privilege escalation lokal (port 18094).

Pengguna: alice (user, id 1), bob (user, id 2), carol (admin, id 3).
Sesi lab: cookie user=<nama> (BUKAN mekanisme produksi — hanya lab).
Varian /vuln/* tanpa cek otorisasi; /fixed/* dengan cek server-side.

Ronde 1: vertikal GET /vuln/admin (alice -> 200) + horizontal
  GET /vuln/profile?id=2 (alice membaca bob).
Ronde 2: mass assignment POST /vuln/api/profile {"role":"admin"} +
  horizontal via order: GET /vuln/orders/202 (pesanan bob) + kasus "menu
  admin disembunyikan di UI tapi endpoint terbuka".
Ronde 3: cookie role=admin (UI percaya cookie) vs server-side session role;
  kontrol negatif: endpoint fixed menolak KEDUA upaya (403) — bukti bahwa
  perbaikan bekerja, bukan karena lab mati.
"""
import http.server
import json
import threading
import urllib.parse

USERS = {
    "alice": {"id": 1, "name": "alice", "role": "user", "email": "[EMAIL-REDACTED]", "saldo": 100},
    "bob": {"id": 2, "name": "bob", "role": "user", "email": "[EMAIL-REDACTED]", "saldo": 250},
    "carol": {"id": 3, "name": "carol", "role": "admin", "email": "[EMAIL-REDACTED]", "saldo": 999},
}
ORDERS = {201: {"id": 201, "owner": "alice", "item": "buku"}, 202: {"id": 202, "owner": "bob", "item": "laptop"}}
SESSION_ROLE = {"alice": "user", "bob": "user", "carol": "admin"}  # peran server-side (sumber kebenaran)


class H(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def send_response(self, code, message=None):
        self.send_response_only(code, message)
        self.send_header("Date", self.date_time_string())

    def _send(self, code, obj):
        body = json.dumps(obj).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _who(self):
        cookies = self.headers.get("Cookie", "")
        for part in cookies.split(";"):
            part = part.strip()
            if part.startswith("user="):
                return part[5:]
        return None

    def _cookie_role(self):
        cookies = self.headers.get("Cookie", "")
        for part in cookies.split(";"):
            part = part.strip()
            if part.startswith("role="):
                return part[5:]
        return None

    def do_GET(self):
        u = urllib.parse.urlparse(self.path)
        q = urllib.parse.parse_qs(u.query)
        who = self._who()
        if u.path == "/vuln/admin":
            # VULN: tanpa cek peran sama sekali.
            self._send(200, {"panel": "admin", "secret": "FLAG-LAB-VERTIKAL", "viewer": who})
        elif u.path == "/fixed/admin":
            if who and SESSION_ROLE.get(who) == "admin":
                self._send(200, {"panel": "admin", "viewer": who})
            else:
                self._send(403, {"error": "forbidden — butuh peran admin (server-side)"})
        elif u.path == "/vuln/profile":
            uid = int(q.get("id", [0])[0])
            target = next((x for x in USERS.values() if x["id"] == uid), None)
            self._send(200 if target else 404, target or {"error": "not found"})
        elif u.path == "/fixed/profile":
            uid = int(q.get("id", [0])[0])
            me = USERS.get(who or "")
            if not me or me["id"] != uid:
                self._send(403, {"error": "forbidden — bukan profilmu"})
            else:
                self._send(200, me)
        elif u.path == "/vuln/orders":
            oid = int(q.get("id", [0])[0])
            self._send(200 if oid in ORDERS else 404, ORDERS.get(oid, {"error": "not found"}))
        elif u.path == "/fixed/orders":
            oid = int(q.get("id", [0])[0])
            if oid not in ORDERS or ORDERS[oid]["owner"] != who:
                self._send(403, {"error": "forbidden — bukan pesananmu"})
            else:
                self._send(200, ORDERS[oid])
        elif u.path == "/cookie/admin-panel":
            # VULN Ronde 3: UI/server percaya cookie role=admin.
            if self._cookie_role() == "admin":
                self._send(200, {"panel": "admin", "via": "cookie role=admin (TIDAK AMAN)"})
            else:
                self._send(403, {"error": "forbidden"})
        elif u.path == "/session/admin-panel":
            # FIXED Ronde 3: peran diambil dari sesi server-side, cookie role diabaikan.
            if who and SESSION_ROLE.get(who) == "admin":
                self._send(200, {"panel": "admin", "via": "server-side session"})
            else:
                self._send(403, {"error": "forbidden — peran server-side kamu: %s" % SESSION_ROLE.get(who)})
        elif u.path == "/ui/menu":
            # Menu yang dilihat user biasa: link admin disembunyikan — tapi itu
            # hanya UI, bukan pengamanan (bukti: /vuln/admin tetap 200).
            self._send(200, {"menu": ["beranda", "profil"] if SESSION_ROLE.get(who) != "admin" else ["beranda", "profil", "admin"],
                             "catatan": "link admin disembunyikan di UI untuk non-admin"})
        else:
            self._send(404, {"error": "not found"})

    def do_POST(self):
        u = urllib.parse.urlparse(self.path)
        who = self._who()
        n = int(self.headers.get("Content-Length", 0))
        data = json.loads(self.rfile.read(n) or b"{}")
        if u.path == "/vuln/api/profile":
            # VULN Ronde 2: mass assignment — field role dari body dipercaya.
            if "role" in data and who in USERS:
                USERS[who]["role"] = data["role"]
            self._send(200, {"updated": USERS.get(who), "catatan": "role diambil dari body request"})
        elif u.path == "/fixed/api/profile":
            # FIXED: field role diabaikan; hanya field aman yang diterima.
            allowed = {k: v for k, v in data.items() if k in ("email",)}
            if who in USERS:
                USERS[who].update(allowed)
            self._send(200, {"updated": USERS.get(who), "catatan": "role dari body DIABAIKAN"})
        else:
            self._send(404, {"error": "not found"})


if __name__ == "__main__":
    srv = http.server.HTTPServer(("127.0.0.1", 18094), H)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    import time
    print("Lab privesc di 127.0.0.1:18094")
    try:
        while True:
            time.sleep(3600)
    except KeyboardInterrupt:
        pass
