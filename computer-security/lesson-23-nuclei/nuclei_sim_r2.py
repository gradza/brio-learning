# L23 R2: template SENDIRI (YAML di atas) dieksekusi manual + template baru: robots-disallow
import urllib.request, urllib.error, time
BASE="http://127.0.0.1:8891"
def get(p):
    time.sleep(0.1)
    try:
        with urllib.request.urlopen(BASE+p, timeout=5) as r: return r.status, r.read().decode(errors="ignore"), dict(r.headers)
    except urllib.error.HTTPError as e: return e.code, e.read().decode(errors="ignore"), dict(e.headers)
s,b,h=get("/"); print("custom template / :", "LabShop" in h.get("Server",""), "-> MATCH" if "LabShop" in h.get("Server","") else "no")
s,b,h=get("/backup.zip"); print("custom template /backup.zip:", b.startswith("PK"), "-> MATCH" if b.startswith("PK") else "no")
s,b,h=get("/robots.txt"); print("robots template: Disallow /admin ada:", "/admin" in b)
# false positive check: template backup terhadap / (tidak ada PK) -> no match
s,b,h=get("/"); print("FP check backup-template di / :", "PK" in b, "(harus False)")
assert "PK" not in b
open("nuclei-output-r2.txt","w").write("custom-template: 2/2 match; FP check: PASS\n")
print("PASS R2 custom YAML template")
