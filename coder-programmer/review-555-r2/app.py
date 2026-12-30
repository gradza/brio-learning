import json, os, socket
from http.server import BaseHTTPRequestHandler, HTTPServer

def cek(host, port):
    try:
        with socket.create_connection((host, int(port)), timeout=2): return "ok"
    except OSError: return "gagal"

class H(BaseHTTPRequestHandler):
    def do_GET(self):
        body = json.dumps({"db": cek(os.environ.get("DB_HOST", "db"), os.environ.get("DB_PORT", "5432")),
                           "cache": cek(os.environ.get("CACHE_HOST", "cache"), os.environ.get("CACHE_PORT", "6379"))}).encode()
        self.send_response(200); self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body))); self.end_headers(); self.wfile.write(body)
    def log_message(self, *a): pass

if __name__ == "__main__":
    HTTPServer(("0.0.0.0", 8000), H).serve_forever()
