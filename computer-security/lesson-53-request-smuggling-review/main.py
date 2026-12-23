"""Ronde 2+3 id53: HTTP Request Smuggling defense (lab lokal).
Ronde2: detektor request ambigu CL.TE / TE.CL / CL ganda.
Ronde3: parser ketat: tolak obs-fold, spasi sebelum colon, TE obfuscated."""

def parse_headers(raw):
    head=raw.split("\r\n\r\n",1)[0]
    lines=head.split("\r\n")
    headers=[]
    for line in lines[1:]:
        if line[:1] in (" ","\t"):
            headers.append(("__obs_fold__",line)); continue
        if ":" not in line:
            headers.append(("__malformed__",line)); continue
        name,value=line.split(":",1)
        headers.append((name,value.strip(" ")))  # hanya spasi; \x0b/\x0c harus terlihat sbg obfuscation
    return lines[0],headers

def verdict(raw):
    """Return (aman: bool, alasan). Prinsip: ambigu = tolak (fail closed)."""
    _,headers=parse_headers(raw)
    names=[n.lower() for n,_ in headers]
    if "__obs_fold__" in names: return False,"obs-fold (lanjutan baris) ditolak"
    if "__malformed__" in names: return False,"header tanpa colon ditolak"
    for n,_ in headers:
        if n!=n.strip() or " " in n or "\t" in n:
            return False,f"spasi pada nama header: {n!r}"
    cls=[v for n,v in headers if n.lower()=="content-length"]
    tes=[v.lower() for n,v in headers if n.lower()=="transfer-encoding"]
    if cls and tes: return False,"CL dan TE bersamaan (CL.TE/TE.CL) ditolak"
    if len(set(cls))>1: return False,"Content-Length ganda berbeda ditolak"
    if cls and not cls[0].isdigit(): return False,"Content-Length bukan angka"
    for te in tes:
        if te not in ("chunked","gzip, chunked","deflate, chunked"):
            return False,f"Transfer-Encoding obfuscated ditolak: {te!r}"
    return True,"request tidak ambigu"

CASES=[
 ("POST / HTTP/1.1\r\nHost: lab\r\nContent-Length: 13\r\nTransfer-Encoding: chunked\r\n\r\n0\r\n\r\nSMUGGLED",False,"CL.TE"),
 ("POST / HTTP/1.1\r\nHost: lab\r\nTransfer-Encoding: chunked\r\nContent-Length: 4\r\n\r\n",False,"TE.CL"),
 ("POST / HTTP/1.1\r\nHost: lab\r\nContent-Length: 5\r\nContent-Length: 6\r\n\r\n",False,"CL ganda beda"),
 ("POST / HTTP/1.1\r\nHost: lab\r\nTransfer-Encoding : chunked\r\n\r\n",False,"spasi sebelum colon"),
 ("POST / HTTP/1.1\r\nHost: lab\r\nTransfer-Encoding:\x0bchunked\r\n\r\n",False,"TE vertical-tab obfuscation"),
 ("POST / HTTP/1.1\r\nHost: lab\r\nX-Test: a\r\n folded\r\n\r\n",False,"obs-fold"),
 ("POST / HTTP/1.1\r\nHost: lab\r\nContent-Length: 5\r\n\r\nhello",True,"CL normal"),
 ("POST / HTTP/1.1\r\nHost: lab\r\nTransfer-Encoding: chunked\r\n\r\n5\r\nhello\r\n0\r\n\r\n",True,"chunked normal"),
]
if __name__=="__main__":
    for raw,expected,label in CASES:
        ok,why=verdict(raw)
        print(f"{label:32} aman={ok} ({why})")
        assert ok==expected,label
    print("OK id53: 6 pola smuggling ditolak, 2 request sah lolos (fail closed)")
