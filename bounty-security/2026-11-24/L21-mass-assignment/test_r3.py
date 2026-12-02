# R3: varian baru: field nested {"profile":{"role":"admin"}} + field "verified" mirip nama; keduanya harus ditolak fixed
import urllib.request, json
B="http://127.0.0.1:8893"
def req(m,p,d=None):
    r=urllib.request.Request(B+p, data=json.dumps(d).encode() if d else None, headers={"Content-Type":"application/json"}, method=m)
    with urllib.request.urlopen(r) as x: return json.loads(x.read())
print("fixed nested attempt:", req("PATCH","/api/profile-fixed",{"profile":{"role":"admin"},"verified":True,"email":"[EMAIL-REDACTED]"}))
after=req("GET","/api/profile?user=alice")
print("setelah:", after)
assert after["role"]=="user" and "verified" not in after and after["email"]=="[EMAIL-REDACTED]"
print("PASS R3: nested + alias field ditolak, email sah berubah")
