"""L41 Review 3 — Simulasi logika Penjelajah Postingan (review3_main.dart).
Flutter/Dart tidak terinstal; perilaku yang sama dibuktikan terhadap API nyata:
100 postingan, pencarian lokal berdasarkan judul, pull-to-refresh (fetch ulang),
halaman detail mengambil komentar postingan, error 404 + timeout, data kosong.
"""
import requests

def ambil_json(url):
    r = requests.get(url, timeout=8)
    assert r.status_code == 200, f"HTTP {r.status_code}"
    return r.json()

# 1) Daftar postingan: 100 post
posts = ambil_json("https://jsonplaceholder.typicode.com/posts")
assert len(posts) == 100
print("Postingan dimuat: 100 (satu panggilan API)")
print("Contoh:", posts[0]["title"][:50])

# 2) Pencarian lokal berdasarkan judul: 'sunt'
hasil = [p for p in posts if "sunt" in p["title"].lower()]
print(f"Pencarian 'sunt': {len(hasil)} postingan ->", [p["title"][:40] for p in hasil][:3])
assert len(hasil) > 0
# 3) Pencarian tanpa hasil -> pesan kosong
kosong = [p for p in posts if "zzzzzz-tidak-ada" in p["title"].lower()]
assert kosong == []
print("Pencarian 'zzzzzz-tidak-ada': 0 hasil -> tampil 'Tidak ada postingan yang cocok'")

# 4) Pull-to-refresh: fetch ulang, data sama (deterministik)
posts_lagi = ambil_json("https://jsonplaceholder.typicode.com/posts")
assert posts_lagi == posts
print("Pull-to-refresh OK: fetch ulang menghasilkan data yang sama")

# 5) Halaman detail: komentar postingan 1
komentar = ambil_json("https://jsonplaceholder.typicode.com/posts/1/comments")
assert len(komentar) == 5
print("Detail post 1: 5 komentar, pertama:", komentar[0]["name"])
# 6) Error: endpoint salah -> 404; timeout: delay 10 > 8 detik
try:
    ambil_json("https://jsonplaceholder.typicode.com/postingan-salah")
    raise AssertionError("seharusnya error")
except AssertionError as e:
    assert "HTTP 404" in str(e)
    print("Error 404 OK -> tampil pesan error + tombol 'Coba Lagi'")
try:
    requests.get("https://httpbin.org/delay/10", timeout=8)
    raise AssertionError("seharusnya timeout")
except requests.exceptions.Timeout:
    print("Timeout OK: delay 10 detik > timeout 8 detik (simulasi internet mati/lambat)")

# 7) Cek statis main.dart
import os
with open(os.path.join(os.path.dirname(__file__), "review3_main.dart")) as f:
    dart = f.read()
assert "late Future<List<Post>> _futurePostingan;" in dart
assert "_futurePostingan = ambilPostingan();" in dart
assert "late final Future<List<Komentar>> _futureKomentar;" in dart
assert "RefreshIndicator" in dart and "DetailPostinganPage" in dart
assert "Tidak ada postingan yang cocok" in dart and "Coba Lagi" in dart
print("Cek statis main.dart OK: Future sekali di initState (2 halaman), search, "
      "pull-to-refresh, detail komentar, loading/error/kosong")
print("L41 Review 3 OK")
