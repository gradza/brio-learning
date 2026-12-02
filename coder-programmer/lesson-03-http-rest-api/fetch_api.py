# Pelajaran 3 — HTTP dan REST API Dasar
# Mengambil data dari JSONPlaceholder dengan urllib (tanpa dependensi eksternal),
# lalu mencatat status code, struktur JSON, dan kunci-kuncinya.
import json
import urllib.request


def fetch(url):
    with urllib.request.urlopen(url, timeout=15) as resp:
        print(f"\nURL: {url}")
        print(f"Status code: {resp.status} (200 = berhasil)")
        print(f"Content-Type: {resp.headers.get('Content-Type')}")
        data = json.loads(resp.read().decode("utf-8"))
        if isinstance(data, list):
            print(f"Jenis: list, jumlah item: {len(data)}")
            print(f"Kunci item pertama: {sorted(data[0].keys())}")
            print("Item pertama:", json.dumps(data[0], indent=2)[:600])
        else:
            print(f"Jenis: object, kunci: {sorted(data.keys())}")
            print("Isi:", json.dumps(data, indent=2))
        return data


fetch("https://jsonplaceholder.typicode.com/users")
fetch("https://jsonplaceholder.typicode.com/users/1")
fetch("https://jsonplaceholder.typicode.com/posts/1")
