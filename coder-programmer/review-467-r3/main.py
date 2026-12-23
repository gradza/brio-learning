"""467 r3: model 3 skenario offline. Jujur: tanpa browser/DevTools di sini,
disimulasikan sebagai model; SW nyata ada di service-worker.js."""
import pathlib, json
sw = (pathlib.Path(__file__).parent / "service-worker.js").read_text()
for kunci in ["offline.html", "navigate", "/api/", "application/json", "caches.delete"]:
    assert kunci in sw, kunci
cache = {"/": "shell", "/offline.html": "offline-page"}
def tangani(url, mode, online):
    if url.startswith("/api/"):
        return (200, "data") if online else (503, json.dumps({"error": "offline"}))
    if mode == "navigate":
        if online: return (200, "network")
        return (200, cache.get(url, cache["/offline.html"]))
    return (200, cache.get(url, "network" if online else None))
assert tangani("/", "navigate", False) == (200, "shell")
assert tangani("/baru", "navigate", False) == (200, "offline-page")
kode, body = tangani("/api/produk", "cors", False)
assert kode == 503 and json.loads(body) == {"error": "offline"}  # bukan HTML
print("route tercache OK, route baru -> offline.html, API offline -> JSON 503")
print("467 r3 OK")
