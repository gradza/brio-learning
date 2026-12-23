# Refresh rotation simulasi: simpan hash saja, reuse -> cabut semua
import hashlib,secrets,time
store={}  # hash -> {user,exp,revoked}
def hash_token(t): return hashlib.sha256(t.encode()).hexdigest()
def terbit(user):
 t=secrets.token_urlsafe(24); store[hash_token(t)]={"user":user,"exp":time.time()+7*86400,"revoked":False}
 return t  # cookie httpOnly SameSite=Lax Path=/auth; access 5 menit terpisah
def refresh(t):
 rec=store.get(hash_token(t))
 if not rec or rec["exp"]<time.time(): return 401,None
 if rec["revoked"]:
  for r in store.values():
   if r["user"]==rec["user"]: r["revoked"]=True
  return 401,None
 rec["revoked"]=True; return 200,terbit(rec["user"])
def logout(t):
 rec=store.get(hash_token(t))
 if rec: rec["revoked"]=True
t1=terbit("andi"); s,t2=refresh(t1); assert s==200 and t2!=t1
s,_=refresh(t1); assert s==401  # reuse lama
s,_=refresh(t2); assert s==401  # terbaru ikut dicabut
t3=terbit("andi"); logout(t3); s,_=refresh(t3); assert s==401
print("OK 422 r3 rotation+reuse detection+logout")
open("README.md","w").write("Access token stateless mungkin berlaku sampai kedaluwarsa meski logout. Umur pendek membatasi jendela itu. Session server-side cocok untuk pencabutan instan.\n")
