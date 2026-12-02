#!/usr/bin/env python3
"""
proxy.py — PENGGANTI Burp Proxy + HTTP History (BUKAN Burp Suite).

Burp Suite TIDAK tersedia di VM ini (aplikasi GUI, tidak terinstal),
jadi file ini meniru DUA fungsi intinya dengan Python stdlib saja:
  1. Proxy  : menerima request HTTP dari klien, meneruskannya ke aplikasi
              lab lokal, lalu mengembalikan responsnya.
  2. History: mencatat setiap request/response (metode, URL, status,
              panjang respons, waktu) ke history.jsonl — analog
              Proxy > HTTP history di Burp.

BATAS KEAMANAN (hard-coded, jangan diubah untuk target lain):
  - Hanya meneruskan ke 127.0.0.1:18007 (app.py lab lokal) dan
    127.0.0.1:8767 (lab-03/app_r3.py — /blind-bool ronde 3).
    TAMBAHAN Lesson 7 Ronde 3 (2026-11-22): 8767 ditambahkan supaya
    workflow Proxy -> History -> Repeater bisa menjelajahi /blind-bool
    lab-03 lewat proxy yang sama. Keduanya aplikasi lab MILIK SENDIRI
    di localhost; host lain DITOLAK mentah-mentah (403). Proxy ini
    TIDAK BOLEH dipakai untuk mengintip traffic ke situs mana pun.

Cara pakai:
  1. Jalankan app.py di terminal lain.
  2. python3 proxy.py            (mendengarkan di 127.0.0.1:18080)
  3. curl -x http://127.0.0.1:18080 http://127.0.0.1:18007/search?q=jaket
  4. Lihat tabel history di terminal proxy + isi history.jsonl

Analogi Burp:  Proxy > Intercept off  = traffic tetap lewat & tercatat
di HTTP history, tanpa dijeda. (Intercept on = dijeda untuk diedit —
tidak ditiru di sini; pengeditan dilakukan di repeater.py.)
"""
import json
import time
import urllib.request
import urllib.error
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from datetime import datetime

LISTEN_HOST, LISTEN_PORT = "127.0.0.1", 18080
# SATU-SATUNYA target yang diizinkan (Ronde 3: + lab-03 di 8767).
UPSTREAMS = {
    "127.0.0.1:18007": "http://127.0.0.1:18007",
    "localhost:18007": "http://127.0.0.1:18007",
    "127.0.0.1:8767": "http://127.0.0.1:8767",
    "localhost:8767": "http://127.0.0.1:8767",
}
HISTORY_FILE = "history.jsonl"

# Opener tanpa proxy environment: forwarding ke upstream harus langsung,
# bukan lewat proxy egress VM (akan gagal bila NO_PROXY dikosongkan).
_OPENER = urllib.request.build_opener(urllib.request.ProxyHandler({}))


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def _handle(self, method):
        # curl -x mengirim absolute-URI (http://host:port/path); ambil path-nya.
        path = self.path
        if path.startswith("http://"):
            path = "/" + path.split("/", 3)[-1] if path.count("/") >= 3 else "/"
        # Keamanan: tolak apa pun yang bukan menuju app lab lokal.
        host = self.headers.get("Host", "")
        if host not in UPSTREAMS:
            body = b"proxy lab: hanya 127.0.0.1:18007 dan 127.0.0.1:8767 yang diizinkan"
            self.send_response(403)
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            print(f"[DENIED] {method} {self.path} (Host: {host})")
            return
        length = int(self.headers.get("Content-Length") or 0)
        raw_body = self.rfile.read(length) if length else b""
        url = UPSTREAMS[host] + path
        req = urllib.request.Request(url, data=raw_body or None, method=method)
        for k, v in self.headers.items():
            if k.lower() not in ("host", "content-length", "connection", "proxy-connection"):
                req.add_header(k, v)
        t0 = time.time()
        try:
            with _OPENER.open(req, timeout=10) as resp:
                status, resp_body = resp.status, resp.read()
                ctype = resp.headers.get("Content-Type", "")
        except urllib.error.HTTPError as e:
            status, resp_body, ctype = e.code, e.read(), e.headers.get("Content-Type", "")
        ms = round((time.time() - t0) * 1000, 1)
        try:
            n = sum(1 for _ in open(HISTORY_FILE)) + 1
        except FileNotFoundError:
            n = 1
        entry = {"#": n, "time": datetime.now().isoformat(timespec="seconds"),
                 "method": method, "url": url, "status": status,
                 "length": len(resp_body), "mime": ctype, "ms": ms}
        with open(HISTORY_FILE, "a") as f:
            f.write(json.dumps(entry) + "\n")
        print(f"#{n:<3} {method:<4} {path:<45} -> {status}  {len(resp_body)} byte  {ms} ms")
        self.send_response(status)
        self.send_header("Content-Type", ctype or "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(resp_body)))
        self.end_headers()
        self.wfile.write(resp_body)

    do_GET = lambda s: s._handle("GET")
    do_POST = lambda s: s._handle("POST")


if __name__ == "__main__":
    print(f"[proxy] PENGGANTI Burp Proxy — mendengarkan di http://{LISTEN_HOST}:{LISTEN_PORT}")
    print("[proxy] Hanya meneruskan ke 127.0.0.1:18007 (app lab lokal) dan 127.0.0.1:8767 (lab-03 /blind-bool). Host lain -> 403.")
    print("[proxy] History dicatat ke history.jsonl (analog Proxy > HTTP history).")
    ThreadingHTTPServer((LISTEN_HOST, LISTEN_PORT), Handler).serve_forever()
