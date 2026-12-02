"""SUPLEMEN KOORDINATOR — L53 konvensi status 400 (gap: materi pelajaran menyatakan
"Jika ada yang tidak valid, kembalikan status 400", tetapi latihan agen memakai
422 untuk input tidak valid. 422 adalah konvensi REST yang lebih presisi, tetapi
konvensi pelajaran/Space adalah 400 — suplemen ini membuktikan konvensi 400).
Server HTTP stdlib: POST /produk -> valid 201, tidak valid 400 + pesan spesifik.
Dijalankan: python3 suplemen-status-400.py (server hidup di thread, lalu dites).
"""
import json
import threading
import urllib.request
import urllib.error
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer


class Handler(BaseHTTPRequestHandler):
    users = []
    next_id = 1

    def _kirim(self, status, payload):
        body = json.dumps(payload).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self):
        if self.path != "/produk":
            self._kirim(404, {"error": "tidak ditemukan"})
            return
        try:
            data = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        except Exception:
            self._kirim(400, {"error": "body JSON tidak valid"})
            return
        nama, harga, stok = data.get("nama"), data.get("harga"), data.get("stok")
        if not isinstance(nama, str) or len(nama) < 3:
            self._kirim(400, {"error": "Nama minimal 3 karakter."})
            return
        if not isinstance(harga, (int, float)) or isinstance(harga, bool) or harga <= 0:
            self._kirim(400, {"error": "Harga wajib angka dan lebih dari 0."})
            return
        if not isinstance(stok, int) or isinstance(stok, bool) or stok < 0:
            self._kirim(400, {"error": "Stok wajib bilangan bulat minimal 0."})
            return
        item = {"id": Handler.next_id, "nama": nama, "harga": harga, "stok": stok}
        Handler.next_id += 1
        Handler.users.append(item)
        self._kirim(201, item)

    def log_message(self, *args):
        pass


def post(port, payload):
    req = urllib.request.Request(
        f"http://127.0.0.1:{port}/produk",
        data=json.dumps(payload).encode(),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=5) as r:
            return r.status, json.loads(r.read())
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read())


def main():
    srv = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    port = srv.server_address[1]
    t = threading.Thread(target=srv.serve_forever, daemon=True)
    t.start()
    try:
        s, b = post(port, {"nama": "Kopi", "harga": 20000, "stok": 5})
        assert (s, b["id"]) == (201, 1), (s, b)
        print("PASS valid -> 201, id 1")
        s, b = post(port, {"nama": "Ko", "harga": 20000, "stok": 5})
        assert s == 400 and b["error"] == "Nama minimal 3 karakter.", (s, b)
        print("PASS nama pendek -> 400 'Nama minimal 3 karakter.'")
        s, b = post(port, {"nama": "Kopi", "harga": "mahal", "stok": 5})
        assert s == 400 and b["error"] == "Harga wajib angka dan lebih dari 0.", (s, b)
        print("PASS harga teks -> 400 'Harga wajib angka dan lebih dari 0.'")
        s, b = post(port, {"nama": "Kopi", "harga": 20000, "stok": -1})
        assert s == 400 and b["error"] == "Stok wajib bilangan bulat minimal 0.", (s, b)
        print("PASS stok negatif -> 400 'Stok wajib bilangan bulat minimal 0.'")
        print("SEMUA SUPLEMEN L53 PASS (konvensi pelajaran: invalid -> 400)")
    finally:
        srv.shutdown()


if __name__ == "__main__":
    main()
