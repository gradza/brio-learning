"""499 — PWA offline fallback: uji logika handler via harness Python.

JUJUR: tanpa DevTools/browser. Harness ini mensimulasikan percabangan
fetch handler yang sama dengan service-worker.js (navigate -> offline.html
saat network gagal; non-navigasi tidak pernah dibalas HTML), ditambah cek
statis isi berkas. Perilaku browser asli tidak dibuktikan di sini.
Stdlib-only, assert.
"""
from pathlib import Path

BASE = Path(__file__).resolve().parent
APP_SHELL = ["./", "./index.html", "./offline.html", "./styles.css", "./app.js"]


class NetworkError(Exception):
    pass


def simulate_fetch(mode: str, url: str, online: bool, cache: set):
    """Cermin logika service-worker.js. Return (sumber, content_type)."""
    if mode == "navigate":
        if online:
            return ("network", "text/html")
        assert "./offline.html" in cache
        return ("cache:offline.html", "text/html")
    # Non-navigasi: cache-first, lalu network; tidak pernah HTML offline.
    if url in cache:
        return ("cache", "application/octet-stream")
    if online:
        return ("network", "application/octet-stream")
    raise NetworkError(f"offline dan tidak di cache: {url}")


def static_checks() -> None:
    sw = (BASE / "service-worker.js").read_text(encoding="utf-8")
    for asset in APP_SHELL:
        assert f'"{asset}"' in sw, f"app shell kehilangan {asset}"
        if asset != "./":
            assert (BASE / asset[2:]).exists(), f"berkas precache tidak ada: {asset}"
    assert "cache.addAll(APP_SHELL)" in sw          # precache saat install
    assert 'request.mode === "navigate"' in sw      # cabang navigasi
    assert 'caches.match("./offline.html")' in sw   # fallback navigasi
    # offline.html hanya boleh muncul di precache + cabang navigate:
    # pastikan kemunculan fallback berada sebelum cabang non-navigasi.
    assert sw.index('caches.match("./offline.html")') < sw.index("Non-navigasi")
    offline = (BASE / "offline.html").read_text(encoding="utf-8")
    assert "offline" in offline.lower()
    index = (BASE / "index.html").read_text(encoding="utf-8")
    assert "app.js" in index
    assert "serviceWorker" in (BASE / "app.js").read_text(encoding="utf-8")
    print("[ok] statis: precache app shell minimal, cabang navigate, fallback offline.html")


def main() -> None:
    static_checks()
    cache = set(APP_SHELL)

    rows = []
    # Kasus 1: navigasi offline -> offline.html
    src, ctype = simulate_fetch("navigate", "./halaman", online=False, cache=cache)
    assert (src, ctype) == ("cache:offline.html", "text/html")
    rows.append(("1", "navigasi offline", src))

    # Kasus 2: navigasi online -> network
    src, ctype = simulate_fetch("navigate", "./halaman", online=True, cache=cache)
    assert (src, ctype) == ("network", "text/html")
    rows.append(("2", "navigasi online", src))

    # Kasus 3: non-navigasi offline, tidak di cache -> error, BUKAN HTML
    try:
        simulate_fetch("image", "./foto.png", online=False, cache=cache)
        raise AssertionError("seharusnya NetworkError")
    except NetworkError:
        rows.append(("3", "gambar offline (non-navigasi)", "NetworkError, bukan HTML"))

    # Bonus: aset app shell non-navigasi tetap dari cache saat offline.
    src, _ = simulate_fetch("style", "./styles.css", online=False, cache=cache)
    assert src == "cache"

    print("\n| # | kasus | hasil simulasi |")
    print("|---|---|---|")
    for num, case, result in rows:
        print(f"| {num} | {case} | {result} |")
    print("\n[catatan jujur] simulasi handler Python + cek statis; "
          "tanpa DevTools/browser, registrasi & lifecycle SW asli belum diuji.")
    print("PASS 499 PWA offline fallback (simulasi handler)")


if __name__ == "__main__":
    main()
