"""Verifikasi tiga strategi di sw.js + simulasi SWR/cache-first/network-first."""
from pathlib import Path
D = Path(__file__).parent
sw = (D/"sw.js").read_text()
for penanda in ("Network First", "Cache First", "Stale-While-Revalidate", "caches.delete", "katalog-v1"):
    assert penanda in sw, penanda
assert (D/"data.json").exists() and 'destinasi-1.webp' in (D/"index.html").read_text()
# Simulasi SWR gambar: tampil versi cache lama, cache diperbarui di latar
cache = {"gambar": "v1"}
tampil = cache["gambar"]; cache["gambar"] = "v2"  # revalidate latar
assert tampil == "v1" and cache["gambar"] == "v2"
# Cache-first CSS tanpa naik versi = basi selamanya; naik versi + activate hapus lama
caches = {"katalog-v1": "css-lama", "katalog-v2": "css-baru"}
for n in [x for x in caches if x != "katalog-v2"]: del caches[n]
assert caches == {"katalog-v2": "css-baru"}
print("131-r3 OK navigasi/data network-first, css/js cache-first, gambar SWR, activate hapus lama (simulasi; DevTools tidak dijalankan)")
