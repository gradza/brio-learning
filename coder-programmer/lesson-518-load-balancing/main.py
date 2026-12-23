# Lesson 518 - Load balancing: 2 server HTTP stdlib di port berbeda,
# round robin di depan, dan bukti session memori-lokal rusak di belakang LB.
import json
import threading
import urllib.error
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

# Store bersama: meniru Redis/database session yang dilihat semua server.
SHARED_SESSIONS = {}
SHARED_LOCK = threading.Lock()


def make_server(name):
    local_sessions = {}  # memori lokal proses ini saja — sumber masalahnya

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def _reply(self, status, payload):
            body = json.dumps({**payload, "server": name}).encode()
            self.send_response(status)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self):
            url = urlparse(self.path)
            q = parse_qs(url.query)
            sid = q.get("session", [""])[0]
            mode = q.get("mode", ["local"])[0]
            store = SHARED_SESSIONS if mode == "shared" else local_sessions
            lock = SHARED_LOCK if mode == "shared" else threading.Lock()
            if url.path == "/login":
                with lock:
                    store[sid] = q.get("user", ["?"])[0]
                self._reply(200, {"ok": True, "mode": mode})
            elif url.path == "/whoami":
                with lock:
                    user = store.get(sid)
                if user is None:
                    self._reply(401, {"error": "session tidak dikenal server ini"})
                else:
                    self._reply(200, {"user": user, "mode": mode})
            else:
                self._reply(404, {"error": "tidak ada"})

    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)  # port bebas dari OS
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server


class RoundRobin:
    def __init__(self, base_urls):
        self.base_urls = base_urls
        self.counter = 0
        self.lock = threading.Lock()

    def next_url(self):
        with self.lock:
            url = self.base_urls[self.counter % len(self.base_urls)]
            self.counter += 1
            return url

    def reset(self):
        with self.lock:
            self.counter = 0


def get(base, path):
    try:
        with urllib.request.urlopen(base + path, timeout=5) as res:
            return res.status, json.loads(res.read())
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read())


def main():
    server_a, server_b = make_server("A"), make_server("B")
    urls = [f"http://127.0.0.1:{s.server_address[1]}" for s in (server_a, server_b)]
    print(f"Server A: {urls[0]}\nServer B: {urls[1]}")
    lb = RoundRobin(urls)
    try:
        # Round robin murni: giliran bergantian A, B, A, B.
        hits = [get(lb.next_url(), "/whoami?session=-&mode=shared")[1]["server"]
                for _ in range(4)]
        print("Round robin 4 request ->", hits)
        assert hits == ["A", "B", "A", "B"]

        # Masalah: session disimpan di memori lokal server A,
        # request berikutnya digilir LB ke server B yang tidak tahu apa-apa.
        lb.reset()
        status, body = get(lb.next_url(), "/login?session=s1&user=sari&mode=local")
        print("login local ->", status, body)
        assert status == 200 and body["server"] == "A"
        status, body = get(lb.next_url(), "/whoami?session=s1&mode=local")
        print("whoami local (server berikutnya) ->", status, body)
        assert status == 401 and body["server"] == "B", "session lokal harus rusak di B"
        print("TERBUKTI: session memori lokal rusak di belakang load balancer.")

        # Perbaikan: session di store bersama — server mana pun bisa menjawab.
        lb.reset()
        status, body = get(lb.next_url(), "/login?session=s2&user=sari&mode=shared")
        print("login shared ->", status, body)
        assert status == 200 and body["server"] == "A"
        status, body = get(lb.next_url(), "/whoami?session=s2&mode=shared")
        print("whoami shared (server berikutnya) ->", status, body)
        assert status == 200 and body["server"] == "B" and body["user"] == "sari"
        print("TERBUKTI: store bersama membuat session selamat melewati LB.")
    finally:
        server_a.shutdown()
        server_b.shutdown()
    print("\nOK lesson 518: round robin + session lokal rusak + store bersama lulus.")


if __name__ == "__main__":
    main()
