# Simulasi ffuf: rate 10 req/detik, 5 thread max (pakai 2 thread aman), filter 404 + ukuran 404 normal (28 byte)
import urllib.request, urllib.error, time, threading
BASE="http://127.0.0.1:8891"
WORDS=["admin","admin/login","backup.zip",".git/config","api/users","robots.txt","old.php","config.php.bak","secret","wp-admin",".env","hidden","debug","test"]
NOTFOUND_LEN=len(b"404 Not Found - lab page missing")
results=[]; lock=threading.Lock()
def probe(w):
    time.sleep(0.1)  # 10 req/detik
    try:
        with urllib.request.urlopen(BASE+"/"+w, timeout=5) as r: code,body=r.status,r.read()
    except urllib.error.HTTPError as e: code,body=e.code,e.read()
    except Exception as e: code,body=0,str(e).encode()
    if code!=404 and len(body)!=NOTFOUND_LEN:
        with lock: results.append((w,code,len(body)))
    print(f"{w}: {code} {len(body)}B {'HIT' if code!=404 else 'filtered-404'}")
threads=[threading.Thread(target=lambda ws=WORDS[i::2]: [probe(w) for w in ws]) for i in range(2)]
[t.start() for t in threads]; [t.join() for t in threads]
print("HITS:",results)
assert len(results)>=5, results
open("ffuf-output.txt","w").write("\n".join(f"{w} {c} {n}B" for w,c,n in results)+f"\nTOTAL_HITS={len(results)}\n")
print("PASS ffuf-sim")
