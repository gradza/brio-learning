# Lab lokal L20: reset-password, 2 akun lab milik sendiri (alice, bob). Localhost only.
import http.server, socketserver, json, secrets, time
USERS={"[EMAIL-REDACTED]":{"pw":"old-alice","role":"user"},"[EMAIL-REDACTED]":{"pw":"old-bob","role":"user"}}
TOKENS={}  # token -> {email, used, exp}
class H(http.server.BaseHTTPRequestHandler):
    def _j(self,code,obj):
        b=json.dumps(obj).encode(); self.send_response(code); self.send_header("Content-Type","application/json"); self.send_header("Content-Length",str(len(b))); self.end_headers(); self.wfile.write(b)
    def _body(self):
        n=int(self.headers.get("Content-Length") or 0); return json.loads(self.rfile.read(n) or b"{}")
    def do_POST(self):
        if self.path=="/request-reset":
            d=self._body(); email=d.get("email")
            if email not in USERS: return self._j(200,{"ok":True,"note":"jika akun ada, email dikirim"})  # tidak bocorkan keberadaan
            tok=secrets.token_urlsafe(32); TOKENS[tok]={"email":email,"used":False,"exp":time.time()+900}
            return self._j(200,{"ok":True,"token":tok,"expires_in_s":900})
        if self.path=="/reset":
            d=self._body(); t=TOKENS.get(d.get("token",""))
            if not t: return self._j(400,{"error":"token tidak valid"})
            if t["used"]: return self._j(400,{"error":"token sudah dipakai"})
            if time.time()>t["exp"]: return self._j(400,{"error":"token kedaluwarsa"})
            # R1: token TIDAK terikat email di versi rentan? Di lab ini token terikat; uji param email lain di test script
            if d.get("email") and d["email"]!=t["email"]:
                return self._j(400,{"error":"token tidak cocok dengan email"})
            USERS[t["email"]]["pw"]=d.get("new_password",""); t["used"]=True
            return self._j(200,{"ok":True,"reset_for":t["email"]})
        return self._j(404,{"error":"nope"})
    def log_message(self,*a): pass
    def send_response(self,code,message=None):
        super().send_response(code,message); self.send_header("Server","LabReset/1.0")
socketserver.TCPServer.allow_reuse_address=True
if __name__=="__main__":
    with socketserver.TCPServer(("127.0.0.1",8892),H) as s: s.serve_forever()
