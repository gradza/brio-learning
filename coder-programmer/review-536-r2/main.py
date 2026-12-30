import json, os
import requests

def ambil_users(url, cache="data/users.json"):
    try:
        r = requests.get(url, timeout=5); r.raise_for_status()
        users = r.json()
        os.makedirs(os.path.dirname(cache), exist_ok=True)
        with open(cache, "w", encoding="utf-8") as f:
            json.dump(users, f, indent=2, ensure_ascii=False)
        return users, "api"
    except requests.RequestException:
        if os.path.exists(cache):
            with open(cache, encoding="utf-8") as f:
                return json.load(f), "cache (data lama digunakan)"
        raise

users, sumber = ambil_users("https://jsonplaceholder.typicode.com/users")
assert len(users) == 10 and sumber == "api"
users2, sumber2 = ambil_users("https://jsonplaceholder.typicode.com/users-salah-404")
assert users2 == users and "cache" in sumber2
biz = [u for u in sorted(users, key=lambda u: u["name"]) if u["email"].endswith(".biz")]
with open("laporan.txt", "w", encoding="utf-8") as f:
    f.write(f"Total pengguna: {len(users)}\n")
    for u in biz: f.write(f"{u['name']} - {u['address']['city']} - {u['email']}\n")
print("536 r2 PASS sumber:", sumber, "->", sumber2, "| .biz:", len(biz))
print(open("laporan.txt").read())
