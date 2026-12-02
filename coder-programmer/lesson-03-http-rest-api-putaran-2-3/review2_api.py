# Review 2 — Pelajaran 3: HTTP dan REST API Dasar
# Ronde 1: GET /users, /users/1, /posts/1.
# V2: GET/POST/PUT/PATCH/DELETE + 404 di /posts dan /users.
# Review 2 (BARU): resource LAIN — /comments, /albums, /photos, /todos
# (query param + resource berbeda; data & endpoint tidak dipakai sebelumnya).
import json
import time
import urllib.error
import urllib.request

BASE = "https://jsonplaceholder.typicode.com"


def panggil(method, path, data=None, timeout=15):
    # Retry 3x untuk gangguan jaringan sesaat (URLError/timeout).
    # HTTPError (mis. 404) BUKAN gangguan jaringan — langsung dikembalikan.
    last = None
    for n in range(1, 4):
        req = urllib.request.Request(BASE + path, method=method)
        body = None
        if data is not None:
            body = json.dumps(data).encode("utf-8")
            req.add_header("Content-Type", "application/json; charset=UTF-8")
        try:
            with urllib.request.urlopen(req, data=body, timeout=timeout) as r:
                return r.status, json.loads(r.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            return e.code, {"error": e.reason}
        except (urllib.error.URLError, TimeoutError, OSError) as e:
            last = e
            print(f"  (percobaan {n}/3 gagal jaringan: {e} — coba lagi...)")
            time.sleep(2)
    raise RuntimeError(f"Gagal {method} {path} setelah 3 percobaan: {last}")


hasil = {}

status, komentar = panggil("GET", "/comments?postId=1")
assert status == 200 and len(komentar) == 5
assert all(k["postId"] == 1 for k in komentar)
hasil["GET /comments?postId=1"] = (
    status,
    f"{len(komentar)} komentar, semua postId=1, pertama: {komentar[0]['email']}",
)

status, album = panggil("GET", "/albums/1")
assert status == 200 and album["id"] == 1 and album["userId"] == 1
hasil["GET /albums/1"] = (status, album["title"])

status, foto = panggil("GET", "/photos?albumId=1")
assert status == 200 and len(foto) == 50
assert all(f["albumId"] == 1 for f in foto)
hasil["GET /photos?albumId=1"] = (status, f"{len(foto)} foto, semua albumId=1")

status, todos = panggil("GET", "/todos?userId=1")
assert status == 200 and len(todos) == 20
assert all(t["userId"] == 1 for t in todos)
selesai = sum(1 for t in todos if t["completed"])
hasil["GET /todos?userId=1"] = (status, f"{len(todos)} todo, selesai: {selesai}")

status, t1 = panggil("GET", "/todos/1")
assert status == 200 and t1["title"] == "delectus aut autem" and t1["completed"] is False
hasil["GET /todos/1"] = (status, t1["title"])

for k, v in hasil.items():
    print(f"OK: {k} -> {v}")
print(f"\nSemua {len(hasil)}/5 panggilan lulus (GET + query param, resource baru).")
