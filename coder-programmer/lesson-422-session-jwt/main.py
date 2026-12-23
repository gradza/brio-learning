import hashlib,hmac,json,base64,time,secrets
def b64(b): return base64.urlsafe_b64encode(b).rstrip(b"=").decode()
def buat_jwt(payload,secret,ttl=60):
    head=b64(json.dumps({"alg":"HS256"}).encode()); body=b64(json.dumps({**payload,"exp":int(time.time())+ttl}).encode())
    sig=b64(hmac.new(secret,f"{head}.{body}".encode(),hashlib.sha256).digest()); return f"{head}.{body}.{sig}"
def verifikasi_jwt(token,secret):
    try:
        head,body,sig=token.split(".")
        harap=b64(hmac.new(secret,f"{head}.{body}".encode(),hashlib.sha256).digest())
        if not hmac.compare_digest(sig,harap): return None
        payload=json.loads(base64.urlsafe_b64decode(body+"="*(-len(body)%4)))
        return payload if payload["exp"]>time.time() else None
    except Exception: return None
class SessionStore:
    def __init__(self): self.data={}
    def buat(self,user): sid=secrets.token_urlsafe(16); self.data[sid]=user; return sid
    def cabut(self,sid): self.data.pop(sid,None)
if __name__=="__main__":
    secret=b"rahasia-latihan"; t=buat_jwt({"sub":"brio"},secret)
    assert verifikasi_jwt(t,secret)["sub"]=="brio"
    assert verifikasi_jwt(t[:-2]+"xx",secret) is None          # tamper ditolak
    assert verifikasi_jwt(buat_jwt({"sub":"brio"},secret,ttl=-1),secret) is None  # kedaluwarsa
    s=SessionStore(); sid=s.buat("brio"); assert s.data[sid]=="brio"; s.cabut(sid); assert sid not in s.data
    print("422 OK JWT HS256 (tamper+expiry ditolak) vs session server-side (bisa dicabut seketika)")
