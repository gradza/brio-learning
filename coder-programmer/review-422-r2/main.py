# Simulasi JWT jti+blacklist (pengganti Express/bcrypt): token = payload.tanda tangan HMAC
import hmac,hashlib,json,base64,time,uuid
SECRET=b"rahasia-latihan"; blacklist={}
def b64(x): return base64.urlsafe_b64encode(x).decode().rstrip("=")
def buat(user):
 payload={"sub":user,"jti":str(uuid.uuid4()),"exp":time.time()+900}
 body=b64(json.dumps(payload).encode()); sig=b64(hmac.new(SECRET,body.encode(),hashlib.sha256).digest())
 return f"{body}.{sig}",payload
def verifikasi(token):
 try:
  body,sig=token.split(".")
  if not hmac.compare_digest(sig,b64(hmac.new(SECRET,body.encode(),hashlib.sha256).digest())): return 401
  p=json.loads(base64.urlsafe_b64decode(body+"=="))
 except Exception: return 401
 for j,exp in list(blacklist.items()):
  if exp<time.time(): del blacklist[j]
 if p["jti"] in blacklist or p["exp"]<time.time(): return 401
 return 200
t1,p1=buat("andi"); assert verifikasi(t1)==200
blacklist[p1["jti"]]=p1["exp"]  # POST /logout + clearCookie httpOnly
assert verifikasi(t1)==401
t2,_=buat("andi"); assert verifikasi(t2)==200
print("OK 422 r2 200 -> logout -> 401 -> login baru 200")
print("Blacklist membuat server menyimpan state, mengurangi stateless; session server lebih cocok bila pencabutan instan utama.")
