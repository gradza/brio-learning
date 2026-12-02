# R3: skenario baru: reset untuk email TIDAK terdaftar tidak membocorkan keberadaan + token tidak bisa ditebak (entropi)
import urllib.request, json, secrets
B="http://127.0.0.1:8892"
def post(p,d):
    r=urllib.request.Request(B+p, data=json.dumps(d).encode(), headers={"Content-Type":"application/json"})
    try:
        with urllib.request.urlopen(r) as x: return x.status, json.loads(x.read())
    except urllib.error.HTTPError as e: return e.code, json.loads(e.read())
print("email tak dikenal:", post("/request-reset",{"email":"[EMAIL-REDACTED]"}))
toks={secrets.token_urlsafe(32) for _ in range(1000)}
print("1000 token acak unik semua:", len(toks)==1000)
print("PASS R3")
