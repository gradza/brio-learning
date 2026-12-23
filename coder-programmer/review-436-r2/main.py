# 436 - XSS URL + CSP: cek statis artefak + uji logika app.js di Node (review ronde 2)
import json
import subprocess
from pathlib import Path

folder = Path(__file__).resolve().parent
html = (folder / "index.html").read_text(encoding="utf-8")
js = (folder / "app.js").read_text(encoding="utf-8")

CSP = ("default-src 'self'; script-src 'self'; object-src 'none'; "
       "base-uri 'self'; img-src 'self' https: data:")
assert CSP in html, "meta CSP persis harus ada"
assert "unsafe-inline" not in html and "unsafe-inline" not in js
assert "onclick" not in html and "onerror" not in html     # tanpa inline handler
assert '<script src="app.js"' in html                      # JS eksternal
assert "textContent" in js and "createElement" in js
assert "new URL" in js and '"https:"' in js
assert "innerHTML" not in js                               # tidak ada jalur HTML mentah
print("Cek statis CSP/artefak: lulus")

# Uji logika validasi URL + nama payload sebagai teks, menjalankan app.js asli di Node.
skrip_node = """
const assert = require("assert");
const { validateHttpsUrl, setText } = require(%s);
// Payload skema berbahaya ditolak, termasuk variasi huruf besar/kecil.
assert.strictEqual(validateHttpsUrl("javascript:alert(1)"), null);
assert.strictEqual(validateHttpsUrl("JaVaScRiPt:alert(1)"), null);
assert.strictEqual(validateHttpsUrl("  javascript:alert(1)"), null);
assert.strictEqual(validateHttpsUrl("data:text/html,<script>alert(1)</script>"), null);
assert.strictEqual(validateHttpsUrl("http://contoh.id"), null);
assert.strictEqual(validateHttpsUrl("bukan url"), null);
// URL https valid diterima.
const ok = validateHttpsUrl("https://contoh.id/profil?x=1");
assert.ok(ok && ok.protocol === "https:" && ok.hostname === "contoh.id");
// Nama payload ditulis sebagai teks: textContent persis payload, innerHTML tak tersentuh.
const el = {};
const payload = "<img src=x onerror=alert(1)>";
setText(el, payload);
assert.strictEqual(el.textContent, payload);
assert.strictEqual(el.innerHTML, undefined);
console.log("node: semua assert lulus");
""" % json.dumps(str(folder / "app.js"))

hasil = subprocess.run(["node", "-e", skrip_node], capture_output=True, text=True)
print(hasil.stdout.strip())
assert hasil.returncode == 0, hasil.stderr
print("436 OK: semua assert lulus.")
