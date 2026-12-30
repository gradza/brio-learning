"""Review 515 r2: PWA offline — validator + simulasi logika cache.

Catatan jujur: ini simulasi logika di Python (dict meniru Cache Storage),
BUKAN uji DevTools/browser sungguhan. Berkas nyata yang divalidasi:
index.html, manifest.webmanifest, sw.js, offline.html di folder ini.
"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
CACHE_AKTIF = "belanja-v2"
PRECACHE = ["/", "/index.html", "/offline.html", "/manifest.webmanifest"]


class CacheStorageSim:
    """Meniru Cache Storage: nama cache -> {url: isi}."""

    def __init__(self):
        self.caches = {"belanja-v1": {"/": "lama", "/index.html": "lama"}}

    def install(self, nama, urls):
        self.caches[nama] = {u: f"isi {u} dari {nama}" for u in urls}

    def activate(self, nama_aktif):
        for nama in list(self.caches):
            if nama != nama_aktif:
                del self.caches[nama]

    def match(self, url):
        for isi in self.caches.values():
            if url in isi:
                return isi[url]
        return None


def fetch_sim(storage, url, online):
    """Network-first: online ambil jaringan; offline jatuh ke cache, lalu fallback."""
    if online:
        return f"jaringan:{url}"
    hit = storage.match(url)
    if hit is not None:
        return hit
    return storage.match("/offline.html")  # fallback navigasi tak dikenal


def main():
    manifest = json.loads((HERE / "manifest.webmanifest").read_text(encoding="utf-8"))
    assert manifest["display"] == "standalone", manifest
    assert manifest["name"] and manifest["start_url"]
    ukuran = {ikon["sizes"] for ikon in manifest["icons"]}
    assert {"192x192", "512x512"} <= ukuran, ukuran
    print(f"manifest OK: name={manifest['name']!r} display=standalone ikon={sorted(ukuran)}")

    sw = (HERE / "sw.js").read_text(encoding="utf-8")
    for wajib in ("belanja-v2", "caches.delete", "offline.html", "activate", "fetch"):
        assert wajib in sw, f"sw.js tidak memuat {wajib!r}"
    assert "belanja-v1" not in sw.split("CACHE_NAME")[1].split(";")[0], "cache aktif harus v2"
    print("sw.js OK: cache belanja-v2, activate menghapus cache lama, fallback offline.html")

    index = (HERE / "index.html").read_text(encoding="utf-8")
    assert 'rel="manifest"' in index and "serviceWorker" in index
    assert "Offline" in (HERE / "offline.html").read_text(encoding="utf-8")
    print("index.html + offline.html OK: manifest ter-link, SW didaftarkan, halaman offline ada")

    s = CacheStorageSim()
    assert set(s.caches) == {"belanja-v1"}
    s.install(CACHE_AKTIF, PRECACHE)
    assert set(s.caches) == {"belanja-v1", "belanja-v2"}, "sebelum activate dua cache hidup berdampingan"
    s.activate(CACHE_AKTIF)
    assert set(s.caches) == {"belanja-v2"}, f"sesudah activate harus hanya v2: {set(s.caches)}"
    print("simulasi cache OK: v1 -> install v2 -> activate -> hanya belanja-v2 tersisa")

    assert fetch_sim(s, "/", online=True) == "jaringan:/"
    assert fetch_sim(s, "/index.html", online=False) == "isi /index.html dari belanja-v2"
    tak_dikenal = fetch_sim(s, "/halaman-tidak-ada", online=False)
    assert tak_dikenal == "isi /offline.html dari belanja-v2", tak_dikenal
    print("simulasi fetch OK: online network-first, offline cache, navigasi tak dikenal -> offline.html")

    print("PASS 515: manifest/sw/index/offline valid + simulasi v1->v2 & fallback offline (simulasi Python, bukan DevTools)")


if __name__ == "__main__":
    main()
