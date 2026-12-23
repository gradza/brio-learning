"""Ronde 2+3 id52: SSRF defense (lab lokal).
Ronde2: validator URL allowlist + blokir IP privat/metadata.
Ronde3: anti DNS-rebinding (resolve lalu pin IP, cek ulang) + redirect divalidasi ulang."""
import ipaddress
from urllib.parse import urlparse

ALLOWED_HOSTS={"api.example.com","cdn.example.com"}
BLOCKED_NETS=[ipaddress.ip_network(n) for n in
  ("127.0.0.0/8","10.0.0.0/8","172.16.0.0/12","192.168.0.0/16",
   "169.254.0.0/16","::1/128","fc00::/7","fe80::/10","0.0.0.0/8")]

def ip_blocked(ip):
    addr=ipaddress.ip_address(ip)
    return any(addr in net for net in BLOCKED_NETS) or addr.is_private or addr.is_loopback

def validate_url(url,resolver):
    """resolver(host)->list IP (disuntik agar lab deterministik)."""
    p=urlparse(url)
    if p.scheme not in ("http","https"): return False,"skema ditolak"
    if p.username or p.password: return False,"userinfo ditolak"
    host=(p.hostname or "").lower()
    if host not in ALLOWED_HOSTS: return False,f"host {host} tidak di allowlist"
    ips=resolver(host)
    if not ips: return False,"DNS kosong"
    for ip in ips:  # SEMUA hasil resolve harus publik (anti rebinding campuran)
        if ip_blocked(ip): return False,f"IP hasil resolve terblokir: {ip}"
    return True,ips[0]  # pin IP ini untuk koneksi, jangan resolve ulang

def follow_redirects(url,resolver,redirect_map,max_hops=3):
    for hop in range(max_hops+1):
        ok,info=validate_url(url,resolver)
        if not ok: return False,f"hop {hop}: {info}"
        nxt=redirect_map.get(url)
        if nxt is None: return True,f"final {url} pin {info}"
        url=nxt
    return False,"terlalu banyak redirect"

if __name__=="__main__":
    dns={"api.example.com":["93.184.216.34"],"cdn.example.com":["93.184.216.35"]}
    r=lambda h:dns.get(h,[])
    assert validate_url("https://api.example.com/data",r)[0]
    for bad in ["http://169.254.169.254/latest/meta-data/",   # metadata cloud
                "http://127.0.0.1/admin","http://[::1]/",
                "https://[EMAIL-REDACTED]/",          # userinfo trick
                "file:///etc/passwd","gopher://api.example.com/"]:
        ok,why=validate_url(bad,r); assert not ok,(bad,why); print("tolak:",bad,"->",why)
    # rebinding: host allowlist tapi resolve ke IP internal -> tolak
    evil=lambda h:["93.184.216.34","10.0.0.5"]
    assert not validate_url("https://api.example.com/",evil)[0]
    # redirect ke metadata -> tolak di hop berikutnya
    redir={"https://api.example.com/go":"http://169.254.169.254/"}
    ok,why=follow_redirects("https://api.example.com/go",r,redir)
    assert not ok; print("redirect ditolak:",why)
    ok,_=follow_redirects("https://api.example.com/go",r,
                          {"https://api.example.com/go":"https://cdn.example.com/final"})
    assert ok
    print("OK id52: allowlist+blokir privat/metadata+pin IP+validasi redirect")
