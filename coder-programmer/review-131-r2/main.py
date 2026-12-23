"""Verifikasi strategi cache di sw.js + simulasi perilaku network/cache-first."""
import json
from pathlib import Path
D = Path(__file__).parent
sw = (D/"sw.js").read_text()
assert "katalog-v1" in sw and "caches.delete" in sw          # versi + hapus cache lama saat activate
assert "data.json" in sw and "catch" in sw                    # network-first + fallback
assert "caches.match(e.request).then" in sw                   # cache-first aset
assert "serviceWorker.register" in (D/"app.js").read_text()
produk = json.loads((D/"data.json").read_text())
assert len(produk) >= 5
# Simulasi: cache lama katalog-v0 terhapus, v1 dipertahankan
caches = {"katalog-v0": {}, "katalog-v1": {"data.json": "harga-lama"}}
for nama in [n for n in caches if n != "katalog-v1"]:
    del caches[nama]
assert list(caches) == ["katalog-v1"]
# Network-first: online ambil baru; offline pakai cache terakhir
def ambil_data(online, harga_jaringan):
    if online:
        caches["katalog-v1"]["data.json"] = harga_jaringan
        return harga_jaringan
    return caches["katalog-v1"]["data.json"]
assert ambil_data(True, "harga-baru") == "harga-baru"
assert ambil_data(False, None) == "harga-baru"   # offline tetap tampil data terakhir
print("131-r2 OK cache-first aset, network-first data.json, activate hapus versi lama (simulasi; DevTools browser tidak dijalankan)")
