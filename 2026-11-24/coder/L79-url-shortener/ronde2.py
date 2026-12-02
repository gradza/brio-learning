"""L79 Ronde 2 — latihan BARU: server shortener nyata (SQLite + base62 + redirect + hitung klik)."""
import sqlite3, os
from http.server import BaseHTTPRequestHandler, HTTPServer
import json, threading, urllib.request
ALFABET = "0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ"
def base62(n):
    if n == 0: return ALFABET[0]
    out = ""
    while n > 0:
        n, s = divmod(n, 62); out = ALFABET[s] + out
    return out
DB = 'L79-url-shortener/urls.db'
if os.path.exists(DB): os.remove(DB)
con = sqlite3.connect(DB, check_same_thread=False)
con.execute('CREATE TABLE urls (id INTEGER PRIMARY KEY AUTOINCREMENT, kode TEXT UNIQUE, url_asli TEXT, klik INTEGER DEFAULT 0)')
con.commit()
class H(BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def do_POST(self):
        if self.path != '/v1/pendek': return self._kirim(404, {'error': 'tidak dikenal'})
        body = json.loads(self.rfile.read(int(self.headers['Content-Length'])))
        cur = con.execute('INSERT INTO urls (url_asli) VALUES (?)', (body['url'],))
        id_baru = cur.lastrowid
        kode = base62(id_baru)
        con.execute('UPDATE urls SET kode=? WHERE id=?', (kode, id_baru)); con.commit()
        self._kirim(201, {'kode': kode, 'url_pendek': f'http://localhost:3103/{kode}'})
    def do_GET(self):
        kode = self.path.lstrip('/')
        row = con.execute('SELECT url_asli FROM urls WHERE kode=?', (kode,)).fetchone()
        if not row: return self._kirim(404, {'error': 'kode tidak ditemukan'})
        con.execute('UPDATE urls SET klik=klik+1 WHERE kode=?', (kode,)); con.commit()
        self.send_response(302); self.send_header('Location', row[0]); self.end_headers()
    def _kirim(self, kode, obj):
        b = json.dumps(obj).encode()
        self.send_response(kode); self.send_header('Content-Type', 'application/json')
        self.send_header('Content-Length', str(len(b))); self.end_headers(); self.wfile.write(b)
srv = HTTPServer(('127.0.0.1', 3103), H)
threading.Thread(target=srv.serve_forever, daemon=True).start()
def post(url):
    req = urllib.request.Request('http://localhost:3103/v1/pendek', data=json.dumps({'url': url}).encode(),
                                 headers={'Content-Type': 'application/json'}, method='POST')
    return json.loads(urllib.request.urlopen(req).read())
r1 = post('https://contoh.com/artikel/panjang-sekali-tentang-coding')
r2 = post('https://contoh.com/lain')
print('POST 1:', r1); print('POST 2:', r2)
assert r1['kode'] != r2['kode']
# redirect: jangan ikuti redirect, cek status + Location
class NoRedir(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a): return None
opener = urllib.request.build_opener(NoRedir)
try:
    opener.open(f"http://localhost:3103/{r1['kode']}")
except urllib.error.HTTPError as e:
    assert e.code == 302 and e.headers['Location'] == 'https://contoh.com/artikel/panjang-sekali-tentang-coding'
    print(f"GET /{r1['kode']} -> 302 Location: {e.headers['Location']}")
klik = con.execute('SELECT klik FROM urls WHERE kode=?', (r1['kode'],)).fetchone()[0]
assert klik == 1
print(f"Klik tercatat: {klik}")
print("PASS Ronde 2: POST buat kode + GET redirect 302 + hitung klik bekerja (SQLite nyata).")
srv.shutdown()
