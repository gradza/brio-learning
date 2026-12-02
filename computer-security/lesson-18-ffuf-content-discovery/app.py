# Lab lokal L18: aplikasi fiktif di localhost ONLY. Bukan Juice Shop/DVWA (Docker tidak ada).
import http.server, socketserver
ROUTES={"/":"<h1>LabShop lokal</h1>","/admin":"<h1>Admin login</h1>","/admin/login":"login","/backup.zip":"PK fake backup","/.git/config":"[core] repo","/api/users":"[]","/robots.txt":"User-agent: *\nDisallow: /admin","/old.php":"old","/config.php.bak":"DB_PASS=fake"}
class H(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        body=ROUTES.get(self.path)
        if body is None:
            self.send_response(404); self.send_header("Content-Type","text/plain"); self.end_headers(); self.wfile.write(b"404 Not Found - lab page missing")
        else:
            self.send_response(200); self.send_header("Content-Type","text/html"); self.end_headers(); self.wfile.write(body.encode())
    def log_message(self,*a): pass
    server_version="LabShop/1.0"
    sys_version=""
socketserver.TCPServer.allow_reuse_address=True
if __name__=="__main__":
    with socketserver.TCPServer(("127.0.0.1",8891),H) as s: s.serve_forever()
