# Review 3 — Pelajaran 3: HTTP dan REST API Dasar
# Ronde 1: GET /users, /users/1, /posts/1. V2: CRUD + 404 di /posts & /users.
# Review 2: /comments, /albums, /photos, /todos (user 1).
# Review 3 (BARU): fokus USER 2 — /users/2, /posts?userId=2, /albums?userId=2,
# POST /comments (201), dan /posts/5. Data & endpoint berbeda dari semua ronde.
import json
import time
import urllib.error
import urllib.request

BASE = "https://jsonplaceholder.typicode.com"


def panggil(method, path, data=None, timeout=15):
    # Retry 3x untuk gangguan jaringan sesaat (URLError/timeout).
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

status, u2 = panggil("GET", "/users/2")
assert status == 200 and u2["name"] == "Ervin Howell" and u2["username"] == "Antonette"
hasil["GET /users/2"] = (status, f"{u2['name']} ({u2['username']})")

status, posts2 = panggil("GET", "/posts?userId=2")
assert status == 200 and len(posts2) == 10
assert all(p["userId"] == 2 for p in posts2)
hasil["GET /posts?userId=2"] = (status, f"{len(posts2)} post, semua userId=2")

status, albums2 = panggil("GET", "/albums?userId=2")
assert status == 200 and len(albums2) == 10
assert all(a["userId"] == 2 for a in albums2)
hasil["GET /albums?userId=2"] = (status, f"{len(albums2)} album, semua userId=2")

status, baru = panggil(
    "POST",
    "/comments",
    {"postId": 5, "name": "Komentar Review 3", "email": "[EMAIL-REDACTED]",
     "body": "Latihan POST komentar."},
)
assert status == 201 and baru["postId"] == 5
hasil["POST /comments"] = (status, f"id baru {baru.get('id')}")

status, p5 = panggil("GET", "/posts/5")
assert status == 200 and p5["id"] == 5 and p5["userId"] == 1
hasil["GET /posts/5"] = (status, p5["title"])

for k, v in hasil.items():
    print(f"OK: {k} -> {v}")
print(f"\nSemua {len(hasil)}/5 panggilan lulus (GET user 2 + POST 201).")
