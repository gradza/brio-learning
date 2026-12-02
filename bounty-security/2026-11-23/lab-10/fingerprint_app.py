#!/usr/bin/env python3
"""L10 — Lab fingerprinting (stdlib http.server, 3 aplikasi lokal).

App A (port 18090): jujur — header Apache/PHP, cookie PHPSESSID, favicon
  khas, error page 404/500 yang membocorkan framework.
App B (port 18091): MENIPU — header mengaku nginx/ASP.NET, tapi cookie +
  error page + favicon membuktikan ia aplikasi Python yang sama dengan A
  (triangulasi mengalahkan satu header).
App C (port 18092): minimal — hampir tanpa header, favicon generik,
  error page generik (kontrol: apa yang TIDAK bisa disimpulkan).

Favicon: 3 file berbeda -> hash MurmurHash3 (mmh3, seperti Shodan
favicon.hash) -> dicocokkan ke DB lokal kecil (simulasi lookup Shodan;
BUKAN data Shodan asli — tidak ada API key, tidak ada query ke Shodan).
"""
import hashlib
import http.server
import threading

FAVICONS = {
    "php-app": bytes([0x89, 0x50, 0x4E, 0x47]) + b"PHP-APP-FAVICON-v1",
    "python-app": bytes([0x89, 0x50, 0x4E, 0x47]) + b"PYTHON-APP-FAVICON-v1",
    "generic": bytes([0x89, 0x50, 0x4E, 0x47]) + b"GENERIC-FAVICON",
}

# DB lokal: hash -> produk (dibangun dari favicon yang KITA buat sendiri).
import mmh3

KNOWN_HASHES = {}
for name, data in FAVICONS.items():
    KNOWN_HASHES[mmh3.hash(data)] = name


def make_handler(kind):
    class H(http.server.BaseHTTPRequestHandler):
        def log_message(self, *a):
            pass

        def send_response(self, code, message=None):
            # TEMUAN RONDE 3 (bug lab sendiri): BaseHTTPRequestHandler.send_response()
            # default menambahkan header "Server: BaseHTTP/0.6 Python/3.12.3" —
            # framework membocorkan identitasnya sendiri sebelum header lab diset.
            # Override ini mematikan kebocoran itu agar header yang terlihat
            # 100% berasal dari konfigurasi lab.
            self.send_response_only(code, message)
            self.send_header("Date", self.date_time_string())

        def _send(self, code, body, extra=None):
            self.send_response(code)
            for k, v in (extra or {}).items():
                self.send_header(k, v)
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self):
            if self.path == "/favicon.ico":
                data = FAVICONS[{"A": "php-app", "B": "python-app", "C": "generic"}[kind]]
                self._send(200, data, {"Content-Type": "image/x-icon"})
                return
            if kind == "A":
                if self.path == "/boom":
                    body = (b"<h1>500 Internal Server Error</h1><pre>PHP Fatal error: "
                            b"Uncaught Exception in /var/www/html/app/Controllers/Home.php:42\n"
                            b"Stack trace:\n#0 /var/www/html/vendor/laravel/framework/src/Illuminate/Routing/Router.php(123): ...</pre>")
                    self._send(500, body, {"Server": "Apache/2.4.52 (Ubuntu)", "X-Powered-By": "PHP/8.1.2",
                                            "Set-Cookie": "PHPSESSID=abc123; path=/"})
                    return
                if self.path == "/tidak-ada":
                    body = b"<h1>404 Not Found</h1><p>Laravel 10.x - route [GET /tidak-ada] not defined.</p>"
                    self._send(404, body, {"Server": "Apache/2.4.52 (Ubuntu)", "X-Powered-By": "PHP/8.1.2"})
                    return
                self._send(200, b"<html><head><title>Lab A</title></head><body>Lab A</body></html>",
                           {"Server": "Apache/2.4.52 (Ubuntu)", "X-Powered-By": "PHP/8.1.2",
                            "Set-Cookie": "PHPSESSID=abc123; path=/"})
            elif kind == "B":
                # Header berbohong (nginx/ASP.NET) — cookie & error page jujur.
                if self.path == "/boom":
                    body = (b"<h1>500 Internal Server Error</h1><pre>Traceback (most recent call last):\n"
                            b'  File "/srv/app/main.py", line 17, in index\n'
                            b"ValueError: boom</pre>")
                    self._send(500, body, {"Server": "nginx/1.18.0", "X-Powered-By": "ASP.NET",
                                            "Set-Cookie": "session=py-xyz; path=/"})
                    return
                if self.path == "/tidak-ada":
                    body = b"<h1>404 Not Found</h1><p>Flask 3.0 - The requested URL was not found on the server.</p>"
                    self._send(404, body, {"Server": "nginx/1.18.0", "X-Powered-By": "ASP.NET"})
                    return
                self._send(200, b"<html><head><title>Lab B</title></head><body>Lab B</body></html>",
                           {"Server": "nginx/1.18.0", "X-Powered-By": "ASP.NET",
                            "Set-Cookie": "session=py-xyz; path=/"})
            else:  # C minimal
                if self.path in ("/boom", "/tidak-ada"):
                    self._send(500 if self.path == "/boom" else 404,
                               b"<h1>Something went wrong</h1>", {})
                    return
                self._send(200, b"<html><head><title>Lab C</title></head><body>Lab C</body></html>", {})
    return H


def serve(port, kind):
    srv = http.server.HTTPServer(("127.0.0.1", port), make_handler(kind))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv


if __name__ == "__main__":
    import sys
    ports = {"A": 18090, "B": 18091, "C": 18092}
    srvs = [serve(p, k) for k, p in ports.items()]
    print("Lab fingerprint berjalan di 127.0.0.1:18090 (A) 18091 (B) 18092 (C)")
    print("Hash DB lokal (mmh3):", {v: k for k, v in KNOWN_HASHES.items()})
    try:
        import time
        while True:
            time.sleep(3600)
    except KeyboardInterrupt:
        pass
