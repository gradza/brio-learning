"""499: verifikasi berkas PWA + simulasi cache v1->v2 (offline).
JUJUR: tanpa browser/DevTools di sini; perilaku cache-first disimulasikan
dengan model dict yang meniru sw.js, bukan bukti offline di browser."""
import pathlib
HERE = pathlib.Path(__file__).parent
sw = (HERE/"sw.js").read_text()
for p in ["app-shell-v2", "caches.delete", "caches.match", "addEventListener"]:
    assert p in sw, p
# Model: v1 tersimpan, lalu v2 activate menghapus v1; fetch offline dari cache.
cache = {"app-shell-v1": {"/index.html": "teks lama"}}
cache["app-shell-v2"] = {"/index.html": "teks baru versi 2"}
for kunci in [k for k in cache if k != "app-shell-v2"]:
    del cache[kunci]                                   # activate: hapus lama
assert list(cache) == ["app-shell-v2"]
offline = cache["app-shell-v2"]["/index.html"]         # fetch saat offline
assert offline == "teks baru versi 2"
print("cache lama terhapus, offline menyajikan:", offline)
print("499 OK (simulasi cache; uji DevTools offline belum dilakukan)")
