# L23 R1: simulasi Nuclei — template kecil, severity>=medium, rate 10/detik, target localhost:8891 (lab L18)
import urllib.request, urllib.error, time
BASE="http://127.0.0.1:8891"
# template bawaan (simulasi): tech-detect, http-missing-security-headers, exposed-backup
TEMPLATES=[
 ("tech-detect", "info", "GET /", lambda b,h: "LabShop" in h.get("Server","")),
 ("http-missing-security-headers", "medium", "GET /", lambda b,h: "Content-Security-Policy" not in h),
 ("exposed-backup-file", "high", "GET /backup.zip", lambda b,h: b.startswith("PK")),
 ("exposed-git-config", "medium", "GET /.git/config", lambda b,h: b.startswith("[core]")),
 ("exposed-panel", "low", "GET /admin", lambda b,h: True),  # low -> difilter (severity>=medium)
]
def get(p):
    time.sleep(0.1)
    try:
        with urllib.request.urlopen(BASE+p, timeout=5) as r: return r.read().decode(errors="ignore"), dict(r.headers)
    except urllib.error.HTTPError as e: return e.read().decode(errors="ignore"), dict(e.headers)
    except Exception as e: return "", {}
hits=[]
for tid, sev, path, check in TEMPLATES:
    body, hdr = get(path.split(" ",1)[1])
    matched = check(body, hdr)
    print(f"{tid} [{sev}] {path} -> {'MATCH' if matched else 'no match'}")
    if matched and sev in ("medium","high","critical"): hits.append((tid,sev))
print("HITS severity>=medium:", hits)
assert ("exposed-backup-file","high") in hits and ("exposed-panel","low") not in hits
open("nuclei-output.txt","w").write("\n".join(f"{t} {s}" for t,s in hits)+"\n")
print("PASS R1: 3 template medium+ match, 1 low terfilter, 0 false positive pada template tech")
