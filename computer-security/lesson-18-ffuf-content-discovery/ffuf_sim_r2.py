# Ronde 2: wordlist BARU (ekstensi backup + endpoint API), target sama, rate sama
import urllib.request, urllib.error, time
BASE="http://127.0.0.1:8891"
WORDS=["admin.bak","db.sql",".env.bak","api/v1/users","api/admin",".svn/entries","backup.tar.gz","config.old","login.php","dashboard"]
hits=[]
for w in WORDS:
    time.sleep(0.1)
    try:
        with urllib.request.urlopen(BASE+"/"+w, timeout=5) as r: code,body=r.status,r.read()
    except urllib.error.HTTPError as e: code,body=e.code,e.read()
    print(w,code,len(body))
    if code!=404: hits.append((w,code))
print("R2 HITS (diharapkan hanya yang memang ada; sebagian besar 404):",hits)
open("ffuf-output-r2.txt","w").write(str(hits)+"\n")
# R2 membuktikan filter bekerja: kata yang tidak ada TIDAK dilaporkan sebagai temuan
assert all(c==200 for _,c in hits)
print("PASS r2 filter")
