# L13 Putaran 2 — Siklus CRUD lengkap di JSONPlaceholder + kasus gagal + perbaikan REST
# Kuis baru: POST /books berhasil membuat buku -> status yang tepat adalah 201 Created (indeks 1).
import json
import urllib.request
import urllib.error

BASE = "https://jsonplaceholder.typicode.com"


def panggil(method, path, data=None):
    import time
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
                return r.status, (json.loads(raw) if raw else {})
        except urllib.error.HTTPError as e:
            return e.code, {"error": e.reason}
        except (urllib.error.URLError, TimeoutError, OSError) as e:
            last = e
            print(f"  (percobaan {perc}/3 gagal jaringan: {e} — coba lagi...)")
            time.sleep(2)
    raise RuntimeError(f"Gagal {method} {path} setelah 3 percobaan: {last}")


hasil = {}

# 1) POST /posts — buat baru
s, d = panggil("POST", "/posts", {"title": "Belajar CRUD V2", "body": "latihan putaran 2", "userId": 2})
print(f"POST /posts -> {s}, id={d.get('id')}")
assert s == 201 and d.get("id") == 101, (s, d)
hasil["POST"] = s

# 2) PUT /posts/1 — ganti seluruh data; PATCH /posts/1 — ubah hanya title
s, d = panggil("PUT", "/posts/1", {"id": 1, "title": "Judul PUT V2", "body": "isi baru penuh", "userId": 1})
print(f"PUT /posts/1 -> {s}, title={d.get('title')}")
assert s == 200 and d["title"] == "Judul PUT V2"
hasil["PUT"] = s
s, d = panggil("PATCH", "/posts/1", {"title": "Judul PATCH V2"})
print(f"PATCH /posts/1 -> {s}, title={d.get('title')}")
assert s == 200 and d["title"] == "Judul PATCH V2"
hasil["PATCH"] = s
print("Perbedaan PUT vs PATCH: PUT mengganti SELURUH representasi resource, PATCH hanya mengubah SEBAGIAN field yang dikirim.")

# 3) DELETE /posts/1
s, d = panggil("DELETE", "/posts/1")
print(f"DELETE /posts/1 -> {s}")
assert s == 200
hasil["DELETE"] = s

# 4) Kasus gagal
s, d = panggil("GET", "/posts/999999")
print(f"GET /posts/999999 -> {s} (404 = resource tidak ditemukan; client meminta id yang tidak ada)")
assert s == 404
hasil["GET 404"] = s
s, d = panggil("POST", "/post-salah", {"title": "x"})
print(f"POST /post-salah -> {s} (404 = rute/resource tidak ada di server)")
assert s == 404
hasil["POST salah 404"] = s

# 5) Perbaiki endpoint yang melanggar REST
perbaikan = [
    ("GET /getAllBooks", "GET /books", "kata kerja 'getAll' tidak perlu; method GET + nama resource jamak sudah berarti mengambil semua"),
    ("POST /createNewBook", "POST /books", "kata kerja 'createNew' tidak perlu; method POST + resource sudah berarti membuat baru"),
    ("GET /deleteBook?id=7", "DELETE /books/7", "penghapusan harus memakai method DELETE dan id di path, bukan GET dengan query"),
]
for lama, baru, alasan in perbaikan:
    print(f"PERBAIKI: {lama} -> {baru} | {alasan}")

print(f"\nSemua langkah CRUD lulus: {hasil}")
print("KUIS: POST berhasil membuat resource -> 201 Created (indeks 1).")
