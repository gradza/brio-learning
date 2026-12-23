import sys
def di_virtualenv(): return sys.prefix!=sys.base_prefix
def parse_requirements(teks):
    hasil={}
    for baris in teks.splitlines():
        baris=baris.strip()
        if not baris or baris.startswith("#"): continue
        nama,_,versi=baris.partition("=="); hasil[nama.strip()]=versi.strip() or None
    return hasil
if __name__=="__main__":
    req=parse_requirements("# komentar\npandas==2.1.4\nrequests\n")
    assert req=={"pandas":"2.1.4","requests":None}
    print(f"423 OK requirements ter-parse {req}; interpreter={sys.executable}; di_virtualenv={di_virtualenv()}")
    print("Perintah nyata: python3 -m venv .venv && .venv/bin/pip install -r requirements.txt")
