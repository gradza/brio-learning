# R2: endpoint FIXED menolak field sensitif; varian baru: coba isAdmin via query + via PUT-like PATCH lain
import urllib.request, json
B="http://127.0.0.1:8893"
def req(m,p,d=None):
    r=urllib.request.Request(B+p, data=json.dumps(d).encode() if d else None, headers={"Content-Type":"application/json"}, method=m)
    with urllib.request.urlopen(r) as x: return json.loads(x.read())
# reset dulu via endpoint rentan ke user biasa
req("PATCH","/api/profile",{"role":"user","isAdmin":False,"isVerified":False})
print("fixed PATCH coba role admin:", req("PATCH","/api/profile-fixed",{"name":"Alice2","role":"admin","isAdmin":True}))
after=req("GET","/api/profile?user=alice")
print("setelah fixed:", after)
assert after["role"]=="user" and after["isAdmin"] is False and after["name"]=="Alice2"
print("PASS R2: allowlist DTO menolak role/isAdmin, field sah tetap berubah")
