# Lab lokal L21: API profil rentan mass assignment vs fixed (DTO allowlist). Localhost only.
import http.server, socketserver, json
DB={"alice":{"name":"Alice","email":"[EMAIL-REDACTED]","role":"user","isAdmin":False,"isVerified":False}}
class H(http.server.BaseHTTPRequestHandler):
    def _j(self,code,obj):
        b=json.dumps(obj).encode(); self.send_response(code); self.send_header("Content-Type","application/json"); self.send_header("Content-Length",str(len(b))); self.end_headers(); self.wfile.write(b)
    def _body(self):
        n=int(self.headers.get("Content-Length") or 0); return json.loads(self.rfile.read(n) or b"{}")
    def do_GET(self):
        if self.path=="/api/profile?user=alice": return self._j(200, DB["alice"])
        if self.path=="/api/profile-full?user=alice":
            # excessive data exposure: respons penuh berisi field sensitif yang UI sembunyikan
            d=dict(DB["alice"]); d.update({"ssn":"000-00-0000 (FAKE)","internal_notes":"VIP palsu","api_key":"lab-only-fake"})
            return self._j(200, d)
        return self._j(404,{"error":"nope"})
    def do_PATCH(self):
        d=self._body()
        if self.path=="/api/profile":
            DB["alice"].update(d)  # RENTAN: semua field diterima
            return self._j(200, DB["alice"])
        if self.path=="/api/profile-fixed":
            ALLOW={"name","email"}
            for k in ALLOW:
                if k in d: DB["alice"][k]=d[k]
            return self._j(200, DB["alice"])
        return self._j(404,{"error":"nope"})
    def log_message(self,*a): pass
    def send_response(self,code,message=None):
        super().send_response(code,message); self.send_header("Server","LabAPI/1.0")
socketserver.TCPServer.allow_reuse_address=True
if __name__=="__main__":
    with socketserver.TCPServer(("127.0.0.1",8893),H) as s: s.serve_forever()
