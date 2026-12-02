# Ronde 3: uji rate-limit lab sendiri + wordlist ketiga (path tersembunyi versi)
import urllib.request, urllib.error, time
BASE="http://127.0.0.1:8891"
WORDS=["v2/admin","internal",".well-known/security.txt","sitemap.xml","health","metrics",".git/HEAD","wp-login.php"]
t0=time.time(); hits=[]
for w in WORDS:
    time.sleep(0.1)
    try:
        with urllib.request.urlopen(BASE+"/"+w, timeout=5) as r: code=r.status
    except urllib.error.HTTPError as e: code=e.code
    print(w,code)
    if code==200: hits.append(w)
print(f"elapsed={time.time()-t0:.2f}s untuk {len(WORDS)} req (>=0.8s membuktikan rate 10/detik dihormati)")
assert time.time()-t0>=0.7
open("ffuf-output-r3.txt","w").write(f"hits={hits} elapsed={time.time()-t0:.2f}\n")
print("PASS r3 rate")
