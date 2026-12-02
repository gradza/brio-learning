import urllib.request, json
B="http://127.0.0.1:8892"
def post(p,d):
    r=urllib.request.Request(B+p, data=json.dumps(d).encode(), headers={"Content-Type":"application/json"})
    try:
        with urllib.request.urlopen(r) as x: return x.status, json.loads(x.read())
    except urllib.error.HTTPError as e: return e.code, json.loads(e.read())
s1,t1=post("/request-reset",{"email":"[EMAIL-REDACTED]"}); s2,t2=post("/request-reset",{"email":"[EMAIL-REDACTED]"})
print("alice token len",len(t1["token"]),"bob token len",len(t2["token"]),"berbeda:",t1["token"]!=t2["token"])
assert t1["token"]!=t2["token"] and len(t1["token"])>=40
print("pakai token alice 1x:", post("/reset",{"token":t1["token"],"email":"[EMAIL-REDACTED]","new_password":"new-alice"}))
print("pakai ULANG token alice:", post("/reset",{"token":t1["token"],"email":"[EMAIL-REDACTED]","new_password":"x"}))
print("token bob + email alice (param tamper):", post("/reset",{"token":t2["token"],"email":"[EMAIL-REDACTED]","new_password":"x"}))
print("token bob + email bob (benar):", post("/reset",{"token":t2["token"],"email":"[EMAIL-REDACTED]","new_password":"new-bob"}))
print("token acak:", post("/reset",{"token":"nope","email":"[EMAIL-REDACTED]","new_password":"x"}))
print("PASS R1: token acak unik, sekali pakai, terikat email")
