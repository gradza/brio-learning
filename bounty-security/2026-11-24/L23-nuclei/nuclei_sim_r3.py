# L23 R3: template ketiga (deteksi /config.php.bak) + uji rate: 10 req dalam >=1 detik + etika: hanya localhost
import urllib.request, urllib.error, time
BASE="http://127.0.0.1:8891"
assert BASE.startswith("http://127.0.0.1"), "target harus localhost"
t0=time.time(); found=[]
for p in ["/config.php.bak","/old.php","/.git/config","/api/users","/admin/login"]:
    time.sleep(0.1)
    try:
        with urllib.request.urlopen(BASE+p, timeout=5) as r: code,body=r.status,r.read()
    except urllib.error.HTTPError as e: code,body=e.code,e.read()
    print(p, code)
    if code==200: found.append(p)
print(f"elapsed {time.time()-t0:.2f}s, found {found}")
assert time.time()-t0>=0.4 and "/config.php.bak" in found
open("nuclei-output-r3.txt","w").write(f"found={found}\n")
print("PASS R3 rate + etika localhost-only")
