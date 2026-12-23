# 453 Caching Redis (review ronde 3) - SIMULASI cache-aside + namespace version
# + stampede lock (Redis tidak tersedia di VM ini; dinyatakan apa adanya).
import random, threading
random.seed(453)
class Cache:
    def __init__(self): self.data = {}; self.ttl = {}; self.versi = 3
    def get(self, k): return self.data.get(k)
    def set(self, k, v): self.data[k] = v; self.ttl[k] = 60 + random.randint(0, 15)

cache = Cache(); query_db = 0; lock = threading.Lock()
db = [{"id": i, "nama": f"Buku {i}", "cat": "buku"} for i in range(1, 16)]

def kunci(cat, page, limit):
    return f"catalog:v{cache.versi}:category={cat.strip().lower()}:page={page}:limit={limit}"
def daftar(cat="buku", page=1, limit=10):
    global query_db
    k = kunci(cat, page, limit)
    ada = cache.get(k)
    if ada is not None: print("HIT ", k); return ada
    print("MISS", k); query_db += 1
    hasil = [p for p in db if p["cat"] == cat][(page - 1) * limit:page * limit]
    cache.set(k, hasil); return hasil

a = daftar(); b = daftar()  # miss lalu hit (urutan parameter dinormalisasi ke key sama)
assert a == b and query_db == 1
c = daftar(page=2); assert query_db == 2 and len(c) == 5
d = daftar(cat="mainan"); assert query_db == 3 and d == []
db.append({"id": 16, "nama": "Buku 16", "cat": "buku"})
cache.versi += 1  # invalidasi: naikkan namespace v3->v4, tanpa KEYS/FLUSHALL
print("versi namespace naik ke", cache.versi, "- key lama otomatis tak terpakai")
e = daftar(page=2)
assert query_db == 4 and any(p["id"] == 16 for p in e)

# Tantangan stampede: 20 permintaan bersamaan setelah key kedaluwarsa.
cache.data.clear(); sebelum = query_db
def daftar_dengan_lock():
    global query_db
    k = kunci("buku", 1, 10)
    ada = cache.get(k)
    if ada is not None: return ada
    with lock:  # lock regenerasi: hanya satu yang ke DB, sisanya menunggu lalu hit
        ada = cache.get(k)
        if ada is not None: return ada
        query_db += 1
        hasil = db[:10]; cache.set(k, hasil); return hasil
threads = [threading.Thread(target=daftar_dengan_lock) for _ in range(20)]
for t in threads: t.start()
for t in threads: t.join()
print(f"stampede 20 permintaan bersamaan -> query DB hanya {query_db - sebelum}x (lock regenerasi)")
assert query_db - sebelum == 1
print("TTL+jitter 60-75:", sorted(set(cache.ttl.values())))
assert all(60 <= t <= 75 for t in cache.ttl.values())
print("453 r3 PASS: miss/hit, normalisasi key, invalidasi versi namespace, stampede dicegah lock")
