import http.server,threading,urllib.request,json
def tambah(a,b): return a+b  # unit
class Handler(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        body=json.dumps({"hasil":tambah(2,3)}).encode()
        self.send_response(200); self.send_header("content-type","application/json"); self.end_headers()
        self.wfile.write(body)
    def log_message(self,*a): pass
if __name__=="__main__":
    assert tambah(2,3)==5 and tambah(-1,1)==0            # unit: cepat, banyak
    srv=http.server.HTTPServer(("127.0.0.1",0),Handler)  # integrasi+e2e: server nyata
    threading.Thread(target=srv.serve_forever,daemon=True).start()
    with urllib.request.urlopen(f"http://127.0.0.1:{srv.server_port}/") as r:
        assert r.status==200 and json.load(r)["hasil"]==5
    srv.shutdown()
    print("432 OK piramida: unit (2) + integrasi/e2e HTTP nyata (1) lulus")
