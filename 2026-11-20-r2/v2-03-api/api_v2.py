# V2 Pelajaran 3 — HTTP dan REST API (lebih sulit dari Ronde 1)
# Ronde 1 hanya GET. Ronde 2: GET + POST + PUT + PATCH + DELETE + 404 + timeout.
import json
import urllib.request
import urllib.error

BASE = "https://jsonplaceholder.typicode.com"


def panggil(method, path, data=None, timeout=15):
    # Coba sampai 3x: jaringan publik kadang gagal sesaat (URLError/timeout).
    # HTTPError (mis. 404) BUKAN kegagalan jaringan — langsung dikembalikan.
    import time
    last_err = None
    for percobaan in range(1, 4):
        req = urllib.request.Request(BASE + path, method=method)
        body = None
        if data is not None:
            body = json.dumps(data).encode("utf-8")
            req.add_header("Content-Type", "application/json; charset=UTF-8")
        try:
            with urllib.request.urlopen(req, data=body, timeout=timeout) as resp:
                return resp.status, json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            return e.code, {"error": e.reason}
        except (urllib.error.URLError, TimeoutError, OSError) as e:
            last_err = e
            print(f"  (percobaan {percobaan}/3 gagal jaringan: {e} — coba lagi...)",
                  flush=True)
            time.sleep(2)
    raise RuntimeError(f"Gagal memanggil {method} {path} setelah 3 percobaan: {last_err}")


hasil = {}

# GET list + satu item
status, users = panggil("GET", "/users")
assert status == 200 and len(users) == 10, (status, len(users))
hasil["GET /users"] = (status, len(users))
status, u1 = panggil("GET", "/users/1")
assert status == 200 and u1["id"] == 1 and u1["name"] == "Leanne Graham"
hasil["GET /users/1"] = (status, u1["name"])

# GET 404 — resource tidak ada harus ditangani, bukan crash
status, _ = panggil("GET", "/users/999999")
assert status == 404, status
hasil["GET /users/999999 (404)"] = (status, "ditangani dengan benar")

# POST — membuat data baru, harus 201
status, baru = panggil("POST", "/posts", {"title": "Belajar API V2", "body": "latihan", "userId": 1})
assert status == 201 and baru["title"] == "Belajar API V2", (status, baru)
hasil["POST /posts"] = (status, baru.get("id"))

# PUT — mengganti penuh, harus 200
status, ganti = panggil("PUT", "/posts/1", {"id": 1, "title": "Judul Baru V2", "body": "isi baru", "userId": 1})
assert status == 200 and ganti["title"] == "Judul Baru V2"
hasil["PUT /posts/1"] = (status, ganti["title"])

# PATCH — mengubah sebagian, harus 200
status, ubah = panggil("PATCH", "/posts/1", {"title": "Judul Patch V2"})
assert status == 200 and ubah["title"] == "Judul Patch V2"
hasil["PATCH /posts/1"] = (status, ubah["title"])

# DELETE — menghapus, harus 200
status, _ = panggil("DELETE", "/posts/1")
assert status == 200, status
hasil["DELETE /posts/1"] = (status, "ok")

for k, v in hasil.items():
    print(f"OK: {k} -> {v}", flush=True)
print(f"\nSemua {len(hasil)}/7 panggilan API lulus (GET, 404, POST 201, PUT, PATCH, DELETE).", flush=True)
from pathlib import Path
with open(Path(__file__).parent / "hasil-api-v2.txt", "w") as f:
    for k, v in hasil.items():
        f.write(f"OK: {k} -> {v}\n")
    f.write(f"\nSemua {len(hasil)}/7 panggilan API lulus.\n")
