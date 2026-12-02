# L13 Putaran 3 — Siklus hidup data + debugging API
# Kuis baru: hapus buku id 12 yang RESTful = DELETE /books/12 (indeks 0).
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
                ct = r.headers.get("Content-Type")
                tabel.append((method, path, data, r.status, str(isi)[:120], ct))
                return r.status, isi, ct
        except urllib.error.HTTPError as e:
            tabel.append((method, path, data, e.code, f"error: {e.reason}", None))
            return e.code, {"error": e.reason}, None
        except (urllib.error.URLError, TimeoutError, OSError) as e:
            last = e
            time.sleep(2)
    raise RuntimeError(f"Gagal {method} {path}: {last}")


# 1) POST /posts
s, d, ct = panggil("POST", "/posts", {"title": "Siklus Hidup R3", "body": "putaran 3", "userId": 3})
print(f"POST /posts -> {s}, id={d.get('id')}, Content-Type={ct}")
assert s == 201 and d.get("id") == 101 and "application/json" in ct

# 2) PATCH hanya judul, lalu PUT seluruh data
s, d, _ = panggil("PATCH", "/posts/1", {"title": "Judul PATCH R3"})
print(f"PATCH /posts/1 -> {s}, title={d.get('title')}")
assert s == 200 and d["title"] == "Judul PATCH R3"
s, d, _ = panggil("PUT", "/posts/1", {"id": 1, "title": "Judul PUT R3", "body": "isi penuh R3", "userId": 1})
print(f"PUT /posts/1 -> {s}, title={d.get('title')}, body={d.get('body')}")
assert s == 200 and d["title"] == "Judul PUT R3"
print("Perbedaan: PATCH hanya mengubah field yang dikirim (judul saja), PUT mengganti seluruh representasi (semua field harus dikirim).")

# 3) DELETE lalu GET lagi
s, d, _ = panggil("DELETE", "/posts/1")
print(f"DELETE /posts/1 -> {s}")
assert s == 200
s, d, _ = panggil("GET", "/posts/1")
print(f"GET /posts/1 setelah DELETE -> {s} (JSONPlaceholder adalah API palsu/latihan: data tidak benar-benar terhapus, jadi GET tetap 200 — di API nyata yang datanya terhapus, GET ini akan 404)")
assert s == 200

# 4) Error handling
s, d, _ = panggil("GET", "/posts/999999")
print(f"GET /posts/999999 -> {s} (404: data dengan id itu tidak ditemukan)")
assert s == 404
s, d, _ = panggil("GET", "/postingan")
print(f"GET /postingan -> {s} (404: endpoint itu tidak ada)")
assert s == 404
print("Arti 404 untuk pengguna awam: 'yang kamu cari tidak ada di server — periksa alamat/id-nya'.")

# 5) Perbaiki endpoint non-RESTful
for lama, baru, alasan in [
    ("GET /getAllBooks", "GET /books", "GET + resource jamak sudah berarti ambil semua, tanpa kata kerja"),
    ("POST /createNewBook", "POST /books", "POST + resource sudah berarti buat baru"),
    ("GET /deleteBook?id=7", "DELETE /books/7", "hapus harus DELETE dengan id di path, bukan GET"),
]:
    print(f"PERBAIKI: {lama} -> {baru} | {alasan}")

print("\n=== TABEL method | URL | body | status | response | Content-Type ===")
for row in tabel:
    print(row)
print("\nKesimpulan: pakai PUT bila mengganti seluruh resource, PATCH bila hanya sebagian field;")
print("GET tidak boleh mengubah data di server karena GET harus aman (safe) dan idempotent —")
print("browser/crawler boleh memanggil GET kapan saja tanpa efek samping.")
print("KUIS: hapus buku id 12 yang RESTful = DELETE /books/12 (indeks 0).")
