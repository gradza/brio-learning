# Review 436 r3 - Komentar kaya b/i saja + CSP.
# KEJUJURAN: DOMPurify tidak terinstal; sanitizer di app.js adalah implementasi
# allowlist kecil buatan sendiri sebagai pengganti, diuji di Node (tersedia).
import json
import subprocess
from pathlib import Path

DI_SINI = Path(__file__).resolve().parent
html = (DI_SINI / "index.html").read_text(encoding="utf-8")
CSP = "default-src 'self'; script-src 'self'; object-src 'none'; base-uri 'self'"
assert CSP in html, "CSP harus persis seperti soal"
assert '<script src="app.js" defer></script>' in html
assert "onclick" not in html and "<script>" not in html  # tanpa inline script
print("CSP dan script eksternal: OK")

KASUS = [
    ("<b>penting</b> dan <i>catatan</i>", "<b>penting</b> dan <i>catatan</i>"),
    ("<svg onload=alert(1)>", ""),
    ("<b onclick=alert(1)>klik</b>", "<b>klik</b>"),
    ('<a href="javascript:alert(1)">klik</a>', "klik"),
]
skrip_node = (
    "const {sanitizeKomentar}=require('./app.js');"
    "const kasus=JSON.parse(process.argv[1]);"
    "console.log(JSON.stringify(kasus.map((k)=>sanitizeKomentar(k))));"
)
proses = subprocess.run(
    ["node", "-e", skrip_node, json.dumps([k for k, _ in KASUS])],
    cwd=DI_SINI, capture_output=True, text=True, timeout=30,
)
assert proses.returncode == 0, proses.stderr
hasil = json.loads(proses.stdout)

print(f"\n{'Input':45s} {'Output':35s} Sesuai?")
for (masukan, diharapkan), keluaran in zip(KASUS, hasil):
    ok = keluaran == diharapkan
    print(f"{masukan:45s} {keluaran or '(kosong)':35s} {'ya' if ok else 'TIDAK'}")
    assert ok, (masukan, keluaran, diharapkan)
    for berbahaya in ("onload", "onclick", "javascript:", "<svg", "<a "):
        assert berbahaya not in keluaran
print("\nSEMUA ASSERT LULUS (sanitizer sendiri di Node; DOMPurify tidak dipakai).")
