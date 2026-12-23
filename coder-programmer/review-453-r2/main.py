# 453 Caching Redis (review ronde 2) - SIMULASI cache-aside in-memory
# (Redis tidak tersedia di VM ini; dinyatakan apa adanya). SCAN dimodelkan
# sebagai iterasi prefix, bukan KEYS.
import random
random.seed(453)
class Cache:
    def __init__(self): self.data = {}; self.ttl = {}; self.log = []
    def get(self, key):
        hit = key in self.data
        self.log.append(f"{'HIT ' if hit else 'MISS'} {key}")
        return self.data.get(key)
    def set(self, key, val, ttl=60):
        self.data[key] = val; self.ttl[key] = ttl + random.randint(0, 10)  # jitter
    def scan_hapus_prefix(self, prefix):
        keys = [k for k in list(self.data) if k.startswith(prefix)]  # model SCAN
        for k in keys: del self.data[k]
        return keys

db = [{"id": i, "nama": f"Produk {i}", "cat": "elektronik"} for i in range(1, 6)]
query_db = 0
cache = Cache()

def kunci(cat, page, sort):
    # kanonis: urutan parameter tetap, nilai dinormalisasi trim+huruf kecil
    return f"products:v1:list:cat={cat.strip().lower()}:page={page}:sort={sort.strip().lower()}"

def daftar(cat="elektronik", page=1, sort="price_asc", gagal=False):
    global query_db
    key = kunci(cat, page, sort)
    ada = cache.get(key)
    if ada is not None: return ada
    query_db += 1
    if gagal: return {"error": 500}  # error TIDAK di-cache
    hasil = [p for p in db if p["cat"] == cat.strip().lower()][(page - 1) * 3:page * 3]
    cache.set(key, hasil)
    return hasil

a = daftar(); b = daftar(sort=" PRICE_ASC ", cat=" Elektronik")  # urutan/format beda, key sama
assert a == b and query_db == 1
c = daftar(page=2); assert query_db == 2 and c != a
d = daftar(cat="pakaian"); assert query_db == 3 and d == []
daftar(cat="mainan", gagal=True); daftar(cat="mainan", gagal=True)
assert query_db == 5  # error tidak tersimpan, DB ditanya lagi
db.append({"id": 6, "nama": "Produk 6", "cat": "elektronik"})
terhapus = cache.scan_hapus_prefix("products:v1:list:cat=elektronik:")
print("invalidasi SCAN menghapus:", terhapus)
e = daftar(page=2)
assert any(p["id"] == 6 for p in e)  # produk baru tampil tanpa menunggu TTL
for baris in cache.log: print(baris)
print("TTL+jitter:", cache.ttl, "| total query DB:", query_db)
assert all(60 <= t <= 70 for t in cache.ttl.values())
print("""Mengapa key daftar lebih rumit dari key detail: kombinasinya meledak
(filter x halaman x sort), satu perubahan produk berdampak ke banyak key
daftar, dan urutan/normalisasi parameter harus kanonis agar tidak duplikat.""")
print("453 r2 PASS: miss->hit kanonis, beda page/cat miss, invalidasi SCAN, error tak di-cache")
