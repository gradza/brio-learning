"""467 PWA offline: validasi artefak sw/index/manifest + simulasi cache hit/miss.
Pengganti jujur: tidak ada browser; service worker TIDAK dijalankan di browser,
logika cache disimulasikan di Python dan artefak divalidasi strukturnya."""
import json, re
from pathlib import Path
d = Path(__file__).parent
sw = (d / "sw.js").read_text()
html = (d / "index.html").read_text()
manifest = json.loads((d / "manifest.json").read_text())
m = re.search(r'CACHE\s*=\s*"([^"]+)"', sw)
assert m and re.search(r"-v\d+$", m.group(1)), "cache harus berversi"
versi = m.group(1)
for aset in ("/index.html", "/app.js", "/style.css", "/manifest.json"):
    assert aset in sw, f"aset {aset} harus di-precache"
assert "caches.match" in sw and "fetch(e.request)" in sw, "strategi: cache-first lalu network"
assert "caches.delete" in sw, "cache lama dibersihkan saat activate"
assert 'rel="manifest"' in html and "serviceWorker" in html and "sw.js" in html
assert manifest["display"] == "standalone" and manifest["icons"]

# Simulasi cache offline
cache = {"/index.html": "<html>offline</html>", "/app.js": "console.log(1)"}
def layani(url, online):
    if url in cache:
        return ("cache-hit", cache[url])
    if online:
        return ("network", f"isi {url}")
    return ("miss-offline", None)
assert layani("/index.html", online=False)[0] == "cache-hit"
assert layani("/baru", online=True)[0] == "network"
assert layani("/baru", online=False) == ("miss-offline", None)
print(f"OK 467: cache {versi}, precache+fetch strategy valid, simulasi hit/miss benar (browser tidak dijalankan)")
