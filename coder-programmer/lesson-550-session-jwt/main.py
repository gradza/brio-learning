import base64, hashlib, hmac, json, os, time
SECRET=b"rahasia-latihan-saja"
def b64(b): return base64.urlsafe_b64encode(b).rstrip(b"=").decode()
def unb64(s): return base64.urlsafe_b64decode(s+"="*(-len(s)%4))
def hash_pw(pw,salt=None):
    salt=salt or os.urandom(16)
    return salt.hex()+"$"+hashlib.pbkdf2_hmac("sha256",pw.encode(),salt,100_000).hex()
def cek_pw(pw,stored):
    salt,_=stored.split("$"); return hmac.compare_digest(hash_pw(pw,bytes.fromhex(salt)),stored)
def buat_jwt(sub,role,ttl=900,now=None):
    now=int(time.time() if now is None else now)
    head=b64(json.dumps({"alg":"HS256","typ":"JWT"}).encode())
    body=b64(json.dumps({"sub":sub,"role":role,"iat":now,"exp":now+ttl}).encode())
    sig=b64(hmac.new(SECRET,f"{head}.{body}".encode(),hashlib.sha256).digest())
    return f"{head}.{body}.{sig}"
def verifikasi(token,now=None):
    try:
        head,body,sig=token.split(".")
        exp_sig=b64(hmac.new(SECRET,f"{head}.{body}".encode(),hashlib.sha256).digest())
        if not hmac.compare_digest(sig,exp_sig): return None
        payload=json.loads(unb64(body))
        if payload["exp"] <= (time.time() if now is None else now): return None
        return payload
    except Exception: return None
USERS={"[EMAIL-REDACTED]":(42,hash_pw("sandi-rahasia"))}
def login(email,pw):
    u=USERS.get(email)
    if not u or not cek_pw(pw,u[1]): return 401,None
    return 200,buat_jwt(u[0],"siswa")
def middleware(headers):
    auth=headers.get("Authorization","")
    if not auth.startswith("Bearer "): return 401
    return 200 if verifikasi(auth[7:]) else 401
if __name__=="__main__":
    code,tok=login("[EMAIL-REDACTED]","sandi-rahasia"); assert code==200 and tok
    assert login("[EMAIL-REDACTED]","salah")[0]==401
    assert middleware({"Authorization":f"Bearer {tok}"})==200
    assert middleware({})==401
    payload=json.loads(unb64(tok.split(".")[1])); assert payload["sub"]==42  # payload terbaca!
    tamper=tok.split(".")[0]+"."+b64(json.dumps({"sub":1,"role":"admin","exp":9999999999}).encode())+"."+tok.split(".")[2]
    assert verifikasi(tamper) is None  # ubah payload merusak tanda tangan
    assert verifikasi(buat_jwt(42,"siswa",ttl=10,now=1000),now=2000) is None  # kedaluwarsa
    print("550 OK JWT HS256 manual, login+middleware 401")
