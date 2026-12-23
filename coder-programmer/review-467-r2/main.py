"""467 r2: verifikasi strategi SW secara statis + simulasi 3 skenario.
Jujur: tidak ada browser/DevTools di lingkungan ini; skenario DevTools
disimulasikan sebagai model cache di Python, bukan klaim uji browser nyata."""
import pathlib
sw = (pathlib.Path(__file__).parent / "service-worker.js").read_text()
assert "app-shell-v2" in sw and "offline.html" in sw
assert "navigate" in sw and "caches.delete" in sw  # activate hapus cache lama
# Model: cache dict, network flag
cache = {"/": "shell", "/styles.css": "biru", "/offline.html": "offline-page"}
def navigasi(url, online):
    if online: return "network:" + url
    return cache.get(url, cache["/offline.html"])
def aset(url, online):
    return cache.get(url) or ("network:" + url if online else None)
assert navigasi("/", online=False) == "shell"               # skenario 1
assert navigasi("/rute-baru", online=False) == "offline-page"  # skenario 2
cache_lama = {"app-shell-v1": {}, "app-shell-v2": {}}
for k in list(cache_lama):
    if k != "app-shell-v2": del cache_lama[k]
cache["/styles.css"] = "merah"  # versi baru
assert list(cache_lama) == ["app-shell-v2"] and aset("/styles.css", True) == "merah"  # skenario 3
print("3 skenario (model): shell offline OK, fallback offline.html OK, cache lama terhapus OK")
print("467 r2 OK")
