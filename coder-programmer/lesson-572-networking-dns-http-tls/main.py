import subprocess, re, sys
def run(cmd):
    r=subprocess.run(cmd,capture_output=True,text=True,timeout=30)
    return r.stdout+r.stderr
hasil={}
for domain in ["example.com","iana.org"]:
    ips=[l for l in run(["dig","+short",domain]).splitlines() if re.match(r"^[0-9.]+$",l.strip())]
    head=run(["curl","-sI","--max-time","20",f"https://{domain}"])
    status=re.search(r"HTTP/[0-9.]+ (\d+)",head)
    server=re.search(r"(?im)^server:\s*(.+)$",head)
    hasil[domain]=(ips, status.group(1) if status else None, server.group(1).strip() if server else "-")
    print(domain, "IP:", ips, "status:", hasil[domain][1], "server:", hasil[domain][2])
assert all(v[0] and v[1] for v in hasil.values()), hasil
print("572 PASS DNS+HTTPS nyata untuk 2 domain")
