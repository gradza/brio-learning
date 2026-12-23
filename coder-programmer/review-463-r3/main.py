# 463 URL shortener viral + alias (review ronde 3): race, cache LRU/TTL, antrean klik.
# Latensi adalah MODEL simulasi deterministik (hit 0,2 ms, miss/DB 5,2 ms), bukan ukur wall-clock.
import random, threading
from collections import OrderedDict, deque

class Shortener:
    def __init__(self):
        self.store = {}
        self.lock = threading.Lock()
        self.cache = OrderedDict()      # kode -> (url|None, kedaluwarsa); None = negative cache
        self.kapasitas, self.ttl, self.ttl_negatif = 100, 60.0, 60.0
        self.now = 0.0                  # jam simulasi (detik)
        self.rng = random.Random(463)
        self.query_db = self.hit = self.negative_hit = self.miss = 0
        self.latensi_total = 0.0
        self.maks_cache = 0
        self.antrean_klik = deque()
        self.klik_tercatat = {}
        self.batch_flush = []
        self.flush_terakhir = 0.0

    def buat_alias(self, alias, url):
        with self.lock:  # insert-if-not-exists atomik di bawah satu lock
            if alias in self.store:
                return 409
            self.store[alias] = url
            self.cache.pop(alias, None)  # invalidasi negative cache lama
            return 201

    def _simpan_cache(self, kode, url, ttl):
        jitter = self.rng.uniform(0, 10)  # TTL+jitter: hindari kedaluwarsa serentak
        self.cache[kode] = (url, self.now + ttl + (jitter if url else 0))
        self.cache.move_to_end(kode)
        while len(self.cache) > self.kapasitas:
            self.cache.popitem(last=False)  # eviksi LRU
        self.maks_cache = max(self.maks_cache, len(self.cache))

    def resolve(self, kode):
        entri = self.cache.get(kode)
        if entri is not None and entri[1] > self.now:
            self.cache.move_to_end(kode)
            self.latensi_total += 0.2
            if entri[0] is None:
                self.negative_hit += 1
                return 404, None
            self.hit += 1
            self._klik(kode)
            return 200, entri[0]
        self.miss += 1
        self.query_db += 1
        self.latensi_total += 5.2
        url = self.store.get(kode)
        self._simpan_cache(kode, url, self.ttl if url else self.ttl_negatif)
        if url is None:
            return 404, None
        self._klik(kode)
        return 200, url

    def _klik(self, kode):
        self.antrean_klik.append(kode)
        if len(self.antrean_klik) >= 100 or self.now - self.flush_terakhir >= 5:
            self.flush_klik()

    def flush_klik(self):
        batch = []
        while self.antrean_klik and len(batch) < 100:
            batch.append(self.antrean_klik.popleft())
        for kode in batch:
            self.klik_tercatat[kode] = self.klik_tercatat.get(kode, 0) + 1
        if batch:
            self.batch_flush.append(len(batch))
        self.flush_terakhir = self.now
        return len(batch)

    def hapus(self, kode, invalidasi=True):
        with self.lock:
            self.store.pop(kode, None)
        if invalidasi:
            self.cache.pop(kode, None)

s = Shortener()
# 1) Race alias: 20 ronde x 2 request bersamaan alias sama, URL berbeda.
for ronde in range(20):
    alias = f"promo-{ronde}"
    barrier = threading.Barrier(2)
    hasil = {}
    def coba(nama, url):
        barrier.wait()
        hasil[nama] = (s.buat_alias(alias, url), url)
    t = [threading.Thread(target=coba, args=(n, f"https://contoh.id/{n}-{ronde}"))
         for n in ("a", "b")]
    [x.start() for x in t]; [x.join() for x in t]
    kode_status = sorted(v[0] for v in hasil.values())
    pemenang = [url for st, url in hasil.values() if st == 201]
    assert kode_status == [201, 409], hasil
    assert len(pemenang) == 1 and s.store[alias] == pemenang[0]  # URL pertama tak tertimpa
print("race alias 20 ronde: selalu 1x201 + 1x409, URL pemenang utuh")

# 2) Beban 10.000: 80% 10 kode populer, 5% invalid sama, 15% acak dari 500 kode lain.
populer = [f"pop{i}" for i in range(10)]
lain = [f"kode{i}" for i in range(500)]
for kode in populer + lain:
    assert s.buat_alias(kode, f"https://contoh.id/{kode}") == 201
rng = random.Random(20261220)
permintaan = []
for _ in range(10000):
    u = rng.random()
    if u < 0.80: permintaan.append(rng.choice(populer))
    elif u < 0.85: permintaan.append("tidak-ada")
    else: permintaan.append(rng.choice(lain))
q0, h0, nh0, m0, l0 = s.query_db, s.hit, s.negative_hit, s.miss, s.latensi_total
sukses = 0
for kode in permintaan:
    s.now += 0.001  # 10 detik simulasi selama beban
    status, _ = s.resolve(kode)
    sukses += status == 200
while s.antrean_klik:
    s.flush_klik()
query, hit, nhit, miss = s.query_db - q0, s.hit - h0, s.negative_hit - nh0, s.miss - m0
hit_rate = (hit + nhit) / 10000
lat_sesudah = (s.latensi_total - l0) / 10000
lat_sebelum = 5.2  # tanpa cache: semua permintaan ke penyimpanan utama
print(f"beban 10000: sukses={sukses} hit={hit} negative_hit={nhit} miss={miss}")
print(f"hit rate={hit_rate:.3f} query penyimpanan utama={query} (tanpa cache 10000)")
print(f"latensi rata-rata model: sebelum cache={lat_sebelum:.2f} ms sesudah={lat_sesudah:.2f} ms")
print(f"cache maks={s.maks_cache}/100 klik tercatat={sum(s.klik_tercatat.values())} "
      f"batch flush={len(s.batch_flush)} (maks {max(s.batch_flush)}/batch)")
assert hit + nhit + miss == 10000 and query == miss
assert hit_rate > 0.82 and query < 1800
assert lat_sesudah < lat_sebelum / 3
assert s.maks_cache <= 100 and max(s.batch_flush) <= 100
assert sum(s.klik_tercatat.values()) == sukses
# Flush berbasis waktu: 1 klik, majukan jam 5 detik, klik berikutnya memicu flush.
s.resolve(populer[0]); s.now += 5.0; s.resolve(populer[0])
assert len(s.antrean_klik) <= 1

# 3) Trade-off TTL + invalidasi saat hapus, dibuktikan.
assert s.buat_alias("sementara", "https://contoh.id/lama") == 201
assert s.resolve("sementara")[0] == 200
s.hapus("sementara", invalidasi=False)               # hapus TANPA invalidasi
assert s.resolve("sementara")[0] == 200              # stale: masih dilayani dari cache
s.hapus("sementara", invalidasi=True)                # hapus DENGAN invalidasi
assert s.resolve("sementara")[0] == 404              # langsung benar
print("hapus tanpa invalidasi -> stale 200; dengan invalidasi -> 404 seketika")
# Negative cache 60 detik: kode dibuat setelah 404 tetap 404 sampai TTL negatif lewat/invalidasi.
assert s.resolve("baru-nanti")[0] == 404
assert s.buat_alias("baru-nanti", "https://contoh.id/baru") == 201  # buat_alias menginvalidasi
assert s.resolve("baru-nanti")[0] == 200
assert s.resolve("belum-ada")[0] == 404
s.store["belum-ada"] = "https://contoh.id/diam-diam"  # muncul tanpa invalidasi
assert s.resolve("belum-ada")[0] == 404              # tertahan negative cache
s.now += 61                                          # lewat TTL negatif 60 dtk
assert s.resolve("belum-ada")[0] == 200
print("negative cache menahan kode baru maks 60 dtk; invalidasi saat buat menghapus penahanan itu")
# TTL positif+jitter: setelah >70 dtk entri kedaluwarsa dan DB ditanya lagi.
q = s.query_db
s.now += 71
assert s.resolve(populer[0])[0] == 200
assert s.query_db == q + 1
print("TTL 60+jitter(0-10) dtk: kedaluwarsa menyebar, miss berikutnya menyegarkan cache")
print("Trade-off TTL: panjang = hit rate tinggi tetapi stale lebih lama; pendek = "
      "lebih segar tetapi query DB naik. Invalidasi eksplisit saat hapus/buat menutup celah stale.")
print(f"OK 463 r3 hit_rate={hit_rate:.3f} query_db={query}/10000 latensi {lat_sebelum:.2f}->{lat_sesudah:.2f} ms race 20x(201+409)")
