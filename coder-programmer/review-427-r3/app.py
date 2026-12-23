# Web sederhana: GET / menampilkan status koneksi database (host = nama service db).
import os, socket
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import urlparse

def status_koneksi(url=None, timeout=1.0):
    url = url or os.environ.get("DATABASE_URL", "postgres://app:x@db:5432/app")
    u = urlparse(url)
    try:
        with socket.create_connection((u.hostname, u.port or 5432), timeout=timeout):
            return f"database {u.hostname}:{u.port} terhubung"
    except OSError as e:
        return f"database {u.hostname}:{u.port} tidak terjangkau ({e.__class__.__name__})"

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        body = ("status: " + status_koneksi()).encode()
        self.send_response(200); self.send_header("Content-Type", "text/plain")
        self.end_headers(); self.wfile.write(body)
    def log_message(self, *a): pass

if __name__ == "__main__":
    HTTPServer(("0.0.0.0", 8080), Handler).serve_forever()
