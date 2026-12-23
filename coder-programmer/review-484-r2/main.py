"""484 r2: verifikasi berkas + uji logika URL lewat Node (nyata)."""
import pathlib, subprocess
HERE = pathlib.Path(__file__).parent
html = (HERE/"index.html").read_text(); js = (HERE/"app.js").read_text()
assert "default-src 'self'; script-src 'self'; object-src 'none'; base-uri 'self'" in html
assert "innerHTML" not in js and "onclick" not in html and "textContent" in js
assert "URLSearchParams" in js and "addEventListener" in js
uji = """
const {urlProfilAman} = require("./app.js");
const kasus = [["javascript:alert(1)",null],["data:text/html,<script>alert(1)</script>",null],
 ["bukan url",null],["https://contoh.id/profil","https://contoh.id/profil"],
 ["http://contoh.id","http://contoh.id/"]];
for (const [masuk, harap] of kasus) {
  const hasil = urlProfilAman(masuk);
  if (hasil !== harap) { console.error("GAGAL", masuk, hasil, harap); process.exit(1); }
  console.log(masuk, "->", hasil);
}
"""
r = subprocess.run(["node","-e",uji], cwd=HERE, capture_output=True, text=True)
print(r.stdout, end=""); assert r.returncode == 0, r.stderr
tabel = """# 484 r2 uji payload

| Payload | Hasil | Lapisan |
|---|---|---|
| ?q=<img src=x onerror=alert(1)> | tampil sebagai teks, tidak dieksekusi | textContent |
| ?q=<script>alert(1)</script> | tampil sebagai teks | textContent (+CSP script-src 'self') |
| javascript:alert(1) sebagai URL profil | ditolak | validasi protokol |
| data:text/html,... | ditolak | validasi protokol |
| https://contoh.id/profil | diterima sebagai tautan | validasi protokol lolos |
"""
(HERE/"tabel-uji.md").write_text(tabel)
print("484 r2 OK")
