# 463 URL shortener cache (review ronde 2): LRU kapasitas 5 + TTL,
# beban miring 80% ke 3 kode panas, latensi DB 50ms vs cache 2ms.
from collections import OrderedDict, Counter, deque

class Shortener:
    def __init__(self, kapasitas=5, ttl=60.0):
        self.db = {}            # kode -> (url, expires_at atau None)
        self.cache = OrderedDict()  # kode -> (url, expires_at_link, cache_expires)
        self.kapasitas, self.ttl = kapasitas, ttl
        self.query_db = 0
        self.antrean_analitik = deque()  # klik dicatat asinkron
        self.klik = Counter()
    def buat(self, kode, url, expires_at=None):
        self.db[kode] = (url, expires_at)
    def update(self, kode, url):
        _, exp = self.db[kode]
        self.db[kode] = (url, exp)
        self.cache.pop(kode, None)  # invalidasi: jangan sajikan URL lama
    def resolve(self, kode, sekarang):
        """-> (status, url, dari_cache)"""
        entri = self.cache.get(kode)
        if entri is not None and sekarang < entri[2]:
            url, exp_link, _ = entri
            if exp_link is not None and sekarang >= exp_link:
                del self.cache[kode]
                return 410, None, True  # kedaluwarsa: TIDAK redirect walau di cache
            self.cache.move_to_end(kode)
            self.antrean_analitik.append(kode)
            return 302, url, True
        if entri is not None:
            del self.cache[kode]  # TTL cache lewat -> ambil ulang dari DB
        self.query_db += 1
        if kode not in self.db:
            return 404, None, False  # 404 tidak di-cache sebagai redirect
        url, exp_link = self.db[kode]
        if exp_link is not None and sekarang >= exp_link:
            return 410, None, False
        self.cache[kode] = (url, exp_link, sekarang + self.ttl)
        while len(self.cache) > self.kapasitas:
            self.cache.popitem(last=False)  # buang LRU
        self.antrean_analitik.append(kode)
        return 302, url, False
    def proses_analitik(self, batch=500):
        n = 0
        while self.antrean_analitik and n < batch:
            self.klik[self.antrean_analitik.popleft()] += 1; n += 1
        return n

# --- Beban utama: 20 kode, 10.000 request, 80% ke 3 kode panas ---
s = Shortener(kapasitas=5, ttl=60.0)
kode = [f"K{i:02d}" for i in range(1, 21)]
for k in kode:
    s.buat(k, f"https://contoh.id/{k}")
panas, dingin = kode[:3], kode[3:]
hits = misses = 0
idx_dingin = 0
for i in range(10000):
    if i % 10 < 8:
        k = panas[i % 3]
    else:
        k = dingin[idx_dingin % 17]; idx_dingin += 1  # dingin bergilir 17 kode
    status, url, dari_cache = s.resolve(k, sekarang=i * 0.01)  # 100 detik simulasi
    assert status == 302 and url == f"https://contoh.id/{k}"
    hits += dari_cache; misses += not dari_cache
hit_rate = hits / 10000
lat_cache = (hits * 2 + misses * 50) / 10000
print(f"request=10000 hits={hits} misses={misses} hit_rate={hit_rate:.2%} query_db={s.query_db}")
print(f"latensi rata-rata dengan cache={lat_cache:.2f}ms vs tanpa cache=50.00ms")
assert hits == 7994 and misses == 2006  # 8000 panas - 3 isi awal - 3 refill TTL; 2000 dingin semua miss (LRU 5)
assert s.query_db == misses
assert hit_rate > 0.75 and lat_cache < 12
assert len(s.cache) == 5 and set(panas) <= set(s.cache)  # kode panas bertahan di LRU

# Analitik asinkron: antrean dikuras worker per batch, total klik per kode.
batch_ke = 0
while s.antrean_analitik:
    s.proses_analitik(500); batch_ke += 1
print(f"analitik: {batch_ke} batch, total klik={sum(s.klik.values())}, "
      f"panas={ {k: s.klik[k] for k in panas} }")
assert batch_ke == 20 and sum(s.klik.values()) == 10000
assert sum(s.klik[k] for k in panas) == 8000 and all(s.klik[k] > 0 for k in kode)

# --- Kasus tepi pada instance terpisah ---
t = Shortener(kapasitas=5, ttl=60.0)
t.buat("promo", "https://contoh.id/promo-lama")
t.buat("sementara", "https://contoh.id/sementara", expires_at=100.0)
assert t.resolve("tidak-ada", 0)[:2] == (404, None)
assert t.resolve("sementara", 50)[0] == 302      # masuk cache
assert t.resolve("sementara", 150)[0] == 410     # kedaluwarsa walau masih di cache
assert "sementara" not in t.cache
assert t.resolve("promo", 0)[1].endswith("promo-lama")
t.update("promo", "https://contoh.id/promo-baru")  # invalidasi
status, url, dari_cache = t.resolve("promo", 1)
assert (status, url, dari_cache) == (302, "https://contoh.id/promo-baru", False)
q = t.query_db
assert t.resolve("promo", 30)[2] is True and t.query_db == q      # hit dalam TTL
assert t.resolve("promo", 100)[2] is False and t.query_db == q + 1  # TTL lewat -> DB lagi
print("kasus tepi: 404, kedaluwarsa 410 dari cache, invalidasi update, TTL refill: benar")
print("Kesimpulan: cache kecil pun efektif pada beban miring karena 3 kode "
      "panas selalu tinggal di LRU; kode dingin bergiliran selalu miss, dan "
      "itu diterima karena hanya 20% beban.")
print("OK 463 r2 hit_rate 79.94%, latensi 11.63ms vs 50ms, analitik 10000 klik")
