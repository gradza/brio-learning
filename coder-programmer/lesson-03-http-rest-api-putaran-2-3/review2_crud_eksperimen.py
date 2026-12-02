# L3 Putaran 2 (server) — Eksperimen CRUD + penanganan error
# Kuis baru: POST berhasil membuat resource -> 201 Created (indeks 1).
import json
import time
import urllib.error
import urllib.request

BASE = "https://jsonplaceholder.typicode.com"
tabel = []


def panggil(method, path, data=None):
    last = None
    for perc in range(1, 4):
        body = None
        req = urllib.request.Request(BASE + path, method=method)
        if data is not None:
            body = json.dumps(data).encode()
            req.add_header("Content-Type", "application/json; charset=UTF-8")
        try:
            with urllib.request.urlopen(req, data=body, timeout=15) as r:
                raw = r.read().decode()
                isi = json.loads(raw) if raw else {}
                tabel.append((method, path, r.status, str(isi)[:100]))
                return r.status, isi
        except urllib.error.HTTPError as e:
            tabel.append((method, path, e.code, f"error: {e.reason}"))
            return e.code, {"error": e.reason}
        except (urllib.error.URLError, TimeoutError, OSError) as e:
            last = e
            time.sleep(2)
    raise RuntimeError(f"Gagal {method} {path}: {last}")


# 1) GET /posts?userId=1 vs GET /posts
s, posts1 = panggil("GET", "/posts?userId=1")
print(f"GET /posts?userId=1 -> {s}, {len(posts1)} post (semua userId=1)")
assert s == 200 and len(posts1) == 10 and all(p["userId"] == 1 for p in posts1)
s, semua = panggil("GET", "/posts")
print(f"GET /posts -> {s}, {len(semua)} post (tanpa filter = semua pengguna)")
assert s == 200 and len(semua) == 100

# 2) POST /posts
s, baru = panggil("POST", "/posts", {"title": "Belajar REST", "body": "Mencoba membuat data baru", "userId": 1})
print(f"POST /posts -> {s}, id baru={baru.get('id')}, title={baru.get('title')!r}")
assert s == 201 and baru.get("id") == 101 and baru["title"] == "Belajar REST"

# 3) PUT lalu DELETE /posts/1
s, d = panggil("PUT", "/posts/1", {"id": 1, "title": "Judul PUT R2", "body": "isi penuh", "userId": 1})
print(f"PUT /posts/1 -> {s}, title={d.get('title')!r}")
assert s == 200
s, d = panggil("DELETE", "/posts/1")
print(f"DELETE /posts/1 -> {s}")
assert s == 200

# 4) Resource tidak ada
s, d = panggil("GET", "/posts/9999")
print(f"GET /posts/9999 -> {s} (404: post itu tidak ada)")
assert s == 404
s, d = panggil("GET", "/users/999")
print(f"GET /users/999 -> {s} (404: user itu tidak ada)")
assert s == 404

print("\n=== TABEL method | URL | status | kesimpulan ===")
for row in tabel:
    print(row)
print("\nKesimpulan: GET mengambil data tanpa mengubah server; POST membuat data baru (201);")
print("PUT mengganti seluruh data; DELETE menghapus data; 200 = berhasil, 201 = berhasil dibuat,")
print("404 = resource tidak ditemukan dan harus ditangani, bukan crash.")
print("KUIS: POST berhasil membuat resource -> 201 Created (indeks 1).")
