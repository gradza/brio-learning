
# Deployment VPS disimulasikan lokal: app HTTP nyata + reverse proxy + restart.
import json, threading, urllib.request
from http.server import BaseHTTPRequestHandler, HTTPServer

class App(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path=="/health":
            body=json.dumps({"status":"ok"}).encode(); kode=200
        else:
            body=b"halo dari app internal"; kode=200
        self.send_response(kode); self.send_header("Content-Type","application/json")
        self.end_headers(); self.wfile.write(body)
    def log_message(self,*a): pass

def reverse_proxy(path, port_internal):
    # Publik :80/:443 -> app internal :3000 (di sini port ephemeral uji).
    rute={"/":"/","/health":"/health"}
    if path not in rute: return 502,"upstream tidak dikenal"
    with urllib.request.urlopen(f"http://127.0.0.1:{port_internal}{rute[path]}",timeout=5) as r:
        return r.status, r.read().decode()

class Layanan:  # systemd/container restart policy: hidup lagi setelah mati
    def __init__(self): self.jalan=False; self.restart=0
    def mulai(self): self.jalan=True
    def mati(self): self.jalan=False
    def pengawas(self):
        if not self.jalan: self.mulai(); self.restart+=1
        return self.jalan

CHECKLIST=["SSH key-only, matikan login password","pasang runtime/Docker",
 "ambil kode (git pull)","variabel lingkungan di .env, bukan di kode",
 "jalankan sebagai layanan (systemd/container restart policy)",
 "reverse proxy Nginx/Caddy :80/:443 -> app :3000","HTTPS via Caddy/Certbot",
 "uji /health","lihat log: journalctl -u app -f / docker logs -f app",
 "firewall: hanya 22/80/443 terbuka"]

if __name__=="__main__":
    server=HTTPServer(("127.0.0.1",0),App); port=server.server_address[1]
    t=threading.Thread(target=server.serve_forever,daemon=True); t.start()
    kode,body=reverse_proxy("/health",port)
    assert kode==200 and json.loads(body)["status"]=="ok"
    assert reverse_proxy("/tidak-ada",port)[0]==502
    server.shutdown()                                     # hentikan...
    server2=HTTPServer(("127.0.0.1",0),App)               # ...jalankan ulang
    t2=threading.Thread(target=server2.serve_forever,daemon=True); t2.start()
    assert reverse_proxy("/health",server2.server_address[1])[0]==200
    server2.shutdown()
    svc=Layanan(); svc.mulai(); svc.mati(); assert svc.pengawas() and svc.restart==1
    assert len(CHECKLIST)==10
    print("OK 587: health via proxy, restart, checklist deploy 10 butir")
    for c in CHECKLIST: print(" -",c)
