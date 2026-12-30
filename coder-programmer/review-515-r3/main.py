"""Review 515 r3 (reviewId 395): update PWA app-v1 -> app-v2.

Basis review-515-r2. Validasi berkas nyata (index/manifest/sw/offline)
+ simulasi Cache Storage: cache v1 hidup, install v2, activate menghapus
semua cache != app-v2, offline menampilkan Versi 2, route baru -> offline.html.
Catatan jujur: simulasi Python, BUKAN uji DevTools/browser sungguhan.
Stdlib only, assert.
"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
CACHE_BARU = "app-v2"
PRECACHE = ["/", "/index.html", "/offline.html", "/manifest.webmanifest"]


class CacheStorageSim:
    """Meniru Cache Storage: nama cache -> {url: isi}."""

    def __init__(self):
        # Keadaan awal: pengguna lama masih di app-v1 (index Versi 1).
        self.caches = {"app-v1": {"/": "Versi 1", "/index.html": "Versi 1"}}

    def install(self, nama, urls, isi_index):
        self.caches[nama] = {u: (isi_index if u in ("/", "/index.html") else f"isi {u}")
                             for u in urls}

    def activate(self, nama_aktif):
        for nama in list(self.caches):
            if nama != nama_aktif:
                del self.caches[nama]

    def match(self, url):
        for isi in self.caches.values():
            if url in isi:
                return isi[url]
        return None


def fetch_sim(storage, url, online, mode="navigate"):
    if online:
        return f"jaringan:{url}"
    hit = storage.match(url)
    if hit is not None:
        return hit
    if mode == "navigate":
        return storage.match("/offline.html")
    raise RuntimeError("offline dan tidak ada di cache")


def main():
    index = (HERE / "index.html").read_text(encoding="utf-8")
    assert "Versi 2" in index and "Versi 1" not in index
    assert 'rel="manifest"' in index and "serviceWorker" in index
    print("index.html OK: teks Versi 2, manifest ter-link, SW didaftarkan")

    manifest = json.loads((HERE / "manifest.webmanifest").read_text(encoding="utf-8"))
    assert manifest["display"] == "standalone" and manifest["name"]
    assert {"192x192", "512x512"} <= {i["sizes"] for i in manifest["icons"]}
    print("manifest.webmanifest OK: standalone, ikon 192/512")

    sw = (HERE / "sw.js").read_text(encoding="utf-8")
    for wajib in ("app-v2", "cache.addAll", "offline.html",
                  "self.skipWaiting()", "self.clients.claim()",
                  "name !== CACHE_NAME", "caches.delete"):
        assert wajib in sw, f"sw.js tidak memuat {wajib!r}"
    # skipWaiting harus di handler install, clients.claim di activate.
    install_part = sw.split("addEventListener('install'")[1].split("addEventListener")[0]
    activate_part = sw.split("addEventListener('activate'")[1].split("addEventListener")[0]
    assert "skipWaiting" in install_part, "skipWaiting harus saat install"
    assert "clients.claim" in activate_part, "clients.claim harus saat activate"
    assert "caches.delete" in activate_part, "cleanup cache lama harus saat activate"
    print("sw.js OK: precache app shell+offline, skipWaiting@install, "
          "cleanup !=app-v2 + clients.claim@activate")

    assert "Offline" in (HERE / "offline.html").read_text(encoding="utf-8")
    print("offline.html OK")

    s = CacheStorageSim()
    assert set(s.caches) == {"app-v1"}
    assert fetch_sim(s, "/", online=False) == "Versi 1"
    s.install(CACHE_BARU, PRECACHE, isi_index="Versi 2")
    assert set(s.caches) == {"app-v1", "app-v2"}, "sebelum activate dua cache hidup"
    s.activate(CACHE_BARU)
    assert set(s.caches) == {"app-v2"}, f"sesudah activate hanya app-v2: {set(s.caches)}"
    print("simulasi cache OK: app-v1 -> install app-v2 -> activate -> hanya app-v2")

    tampil = fetch_sim(s, "/", online=False)
    assert tampil == "Versi 2", tampil
    assert fetch_sim(s, "/index.html", online=False) == "Versi 2"
    print("offline OK: yang tampil Versi 2 (bukan sisa Versi 1)")

    route_baru = fetch_sim(s, "/route-yang-belum-pernah-dibuka", online=False)
    assert route_baru == "isi /offline.html", route_baru
    print("route baru offline OK: fallback ke offline.html")

    print("PASS 515: update app-v1->app-v2 tervalidasi + simulasi cache/offline "
          "(simulasi Python, bukan DevTools)")


if __name__ == "__main__":
    main()
