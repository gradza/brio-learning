#!/usr/bin/env python3
"""L11 — Lab XSS lokal (port 18093): reflected 3 konteks + stored.

Konteks: /search (HTML), /attr (atribut value="..."), /js (JS var '...').
Stored: POST /board (komentar), GET /board?as=admin (tampilan korban kedua).
Varian /fixed/* memakai html.escape(quote=True) + encoding konteks JS.
Payload memakai marker window.__x=N (bukan alert — jsdom tidak punya alert);
eksekusi dibuktikan oleh verify_xss.js (jsdom, runScripts dangerously).
"""
import html
import http.server
import threading
import urllib.parse

COMMENTS = []


def _page(title, body):
    return ("<html><head><title>%s</title></head><body>%s</body></html>" % (title, body)).encode()


class H(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def send_response(self, code, message=None):
        self.send_response_only(code, message)
        self.send_header("Date", self.date_time_string())

    def _send(self, body, ctype="text/html"):
        if isinstance(body, str):
            body = body.encode()
        self.send_response(200)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        u = urllib.parse.urlparse(self.path)
        q = urllib.parse.parse_qs(u.query)
        if u.path == "/search":
            s = q.get("q", [""])[0]
            self._send(_page("Search", "<h1>Hasil untuk: %s</h1>" % s))  # refleksi mentah
        elif u.path == "/fixed/search":
            s = html.escape(q.get("q", [""])[0], quote=True)
            self._send(_page("Search", "<h1>Hasil untuk: %s</h1>" % s))
        elif u.path == "/attr":
            n = q.get("name", [""])[0]
            self._send(_page("Attr", '<form><input value="%s"></form>' % n))
        elif u.path == "/fixed/attr":
            n = html.escape(q.get("name", [""])[0], quote=True)
            self._send(_page("Attr", '<form><input value="%s"></form>' % n))
        elif u.path == "/js":
            n = q.get("name", [""])[0]
            self._send(_page("JS", "<script>var nama='%s'; document.title=nama;</script><p>halo</p>" % n))
        elif u.path == "/fixed/js":
            n = q.get("name", [""])[0].replace("\\", "\\\\").replace("'", "\\'").replace("\n", "\\n")
            self._send(_page("JS", "<script>var nama='%s'; document.title=nama;</script><p>halo</p>" % n))
        elif u.path == "/board":
            viewer = q.get("as", ["alice"])[0]
            items = "".join("<li>%s</li>" % c for c in COMMENTS)
            self._send(_page("Board (%s)" % viewer, "<h1>Papan %s</h1><ul>%s</ul>" % (viewer, items)))
        else:
            self.send_response(404)
            self.send_header("Content-Length", "9")
            self.end_headers()
            self.wfile.write(b"not found")

    def do_POST(self):
        u = urllib.parse.urlparse(self.path)
        if u.path == "/board":
            n = int(self.headers.get("Content-Length", 0))
            body = urllib.parse.parse_qs(self.rfile.read(n).decode())
            COMMENTS.append(body.get("comment", [""])[0])
            self.send_response(303)
            self.send_header("Location", "/board")
            self.send_header("Content-Length", "0")
            self.end_headers()
        else:
            self.send_response(404)
            self.send_header("Content-Length", "9")
            self.end_headers()
            self.wfile.write(b"not found")


if __name__ == "__main__":
    srv = http.server.HTTPServer(("127.0.0.1", 18093), H)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    import time
    print("Lab XSS di 127.0.0.1:18093")
    try:
        while True:
            time.sleep(3600)
    except KeyboardInterrupt:
        pass
