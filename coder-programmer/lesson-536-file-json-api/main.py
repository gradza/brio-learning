"""Tulis/baca file JSON + panggil API HTTP lokal sungguhan dengan requests (terpasang 2.31.0)."""
import json, threading
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
import requests

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        body=json.dumps({"pesan":"halo","n":42}).encode()
        self.send_response(200); self.send_header("Content-Type","application/json")
        self.send_header("Content-Length",str(len(body))); self.end_headers(); self.wfile.write(body)
    def log_message(self,*a): pass

if __name__=="__main__":
    here=Path(__file__).parent; f=here/"data.json"
    data={"nama":"Brio","skor":[90,85,100]}
    f.write_text(json.dumps(data,ensure_ascii=False,indent=2))
    assert json.loads(f.read_text())==data
    server=HTTPServer(("127.0.0.1",0),Handler)  # port 0 = dipilih OS
    t=threading.Thread(target=server.serve_forever,daemon=True); t.start()
    try:
        r=requests.get(f"http://127.0.0.1:{server.server_port}/api",timeout=5)
        assert r.status_code==200 and r.json()=={"pesan":"halo","n":42}
    finally:
        server.shutdown()
    print("536 OK JSON round-trip + GET requests ke server lokal", r.json())
