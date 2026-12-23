
"""484 r3: verifikasi berkas + uji URL lewat Node nyata."""
import pathlib, subprocess
HERE = pathlib.Path(__file__).parent
html=(HERE/"index.html").read_text(); js=(HERE/"app.js").read_text()
assert "default-src 'self'; script-src 'self'; object-src 'none'; base-uri 'self'" in html
assert "textContent" in js and "noopener noreferrer" in js and "addEventListener" in js
# kata terlarang dicek sebagai pemakaian, bukan sekadar disebut
assert ".innerHTML" not in js and "onclick" not in html
uji="""
const {urlHttpsAman}=require("./app.js");
const kasus=[["javascript:alert(1)",null],["http://contoh.id",null],
 ["https://contoh.id","https://contoh.id/"],["bukan url",null]];
for(const [m,h] of kasus){const r=urlHttpsAman(m);
 if(r!==h){console.error("GAGAL",m,r,h);process.exit(1);} console.log(m,"->",r);}
"""
r=subprocess.run(["node","-e",uji],cwd=HERE,capture_output=True,text=True)
print(r.stdout,end=""); assert r.returncode==0, r.stderr
(HERE/"tabel-uji.md").write_text("""# 484 r3 uji payload

| Payload | Konteks | Pertahanan | Hasil |
|---|---|---|---|
| <img src=x onerror=alert(1)> | nama (teks) | textContent | tampil apa adanya, tidak dieksekusi |
| <svg onload=alert(1)> | bio (teks) | textContent | tampil apa adanya |
| javascript:alert(1) | URL | validasi https saja | ditolak, bukan tautan |
| http://contoh.id | URL | validasi https saja | ditolak |
| https://contoh.id | URL | lolos + rel noopener noreferrer | tautan berfungsi |
| app.js sendiri | script | CSP script-src 'self' | tidak diblokir (file eksternal se-origin) |
""")
print("484 r3 OK")
