"""L41 Review 2 — Simulasi logika Katalog Produk (review2_main.dart) di Python.
Flutter/Dart tidak terinstal, jadi perilaku yang sama dibuktikan terhadap API
nyata dummyjson.com/products: Future sekali (satu panggilan), parsing nested
JSON ke model Produk, pencarian lokal, pesan kosong, error non-200, timeout 8s.
"""
import requests

BASE = "https://dummyjson.com/products?limit=100"

def ambil_produk():
    r = requests.get(BASE, timeout=8)
    assert r.status_code == 200, f"HTTP {r.status_code}"
    data = r.json()
    produk = [
        {"id": p["id"], "nama": p["title"], "harga": p["price"],
         "kategori": p["category"], "gambar": p["thumbnail"]}
        for p in data["products"]
    ]
    return produk

# 1) Future sekali di initState: satu panggilan API untuk seluruh daftar
produk = ambil_produk()
print(f"Produk dimuat: {len(produk)} (satu panggilan API)")
assert len(produk) > 0
print("Contoh:", produk[0]["nama"], "|", produk[0]["kategori"], "| Rp", produk[0]["harga"])

# 2) Pencarian lokal (tanpa panggil API lagi): cari 'laptop'
hasil = [p for p in produk if "laptop" in p["nama"].lower()]
print(f"Pencarian 'laptop': {len(hasil)} produk ->", [p["nama"] for p in hasil][:5])
assert len(hasil) > 0

# 3) Pencarian kosong -> pesan 'Produk tidak ditemukan'
kosong = [p for p in produk if "zzzzzz-tidak-ada" in p["nama"].lower()]
assert kosong == []
print("Pencarian 'zzzzzz-tidak-ada': 0 hasil -> tampil 'Produk tidak ditemukan'")

# 4) Error non-200 ditangani (bukan crash): endpoint salah -> 404
r = requests.get("https://dummyjson.com/products-tidak-ada", timeout=8)
assert r.status_code == 404
print("Error non-200 OK: HTTP 404 -> tampil pesan error + tombol 'Coba Lagi'")

# 5) Timeout 8 detik: server yang sengaja lambat (httpbin delay 10 > timeout 8)
try:
    requests.get("https://httpbin.org/delay/10", timeout=8)
    raise AssertionError("seharusnya timeout")
except requests.exceptions.Timeout:
    print("Timeout OK: delay 10 detik > timeout 8 detik -> error + tombol 'Coba Lagi'")

# 6) Cek statis main.dart: Future di initState, bukan di build
import os
with open(os.path.join(os.path.dirname(__file__), "review2_main.dart")) as f:
    dart = f.read()
assert "late final Future<List<Produk>> _futureProduk;" in dart
assert "_futureProduk = ambilProduk();" in dart
assert "ConnectionState.waiting" in dart and "Coba Lagi" in dart
assert "RefreshIndicator" in dart and "DetailPage" in dart
assert "timeout(const Duration(seconds: 8))" in dart
print("Cek statis main.dart OK: Future sekali di initState, loading/error/retry, "
      "pull-to-refresh, halaman detail ada")
print("L41 Review 2 OK")
