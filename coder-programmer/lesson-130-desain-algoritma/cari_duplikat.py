import random, time

def cari_duplikat_loop(data):
    duplikat = []
    for i in range(len(data)):
        for j in range(i + 1, len(data)):
            if data[i] == data[j] and data[i] not in duplikat:
                duplikat.append(data[i])
    return duplikat

def cari_duplikat_set(data):
    terlihat, duplikat = set(), []
    for x in data:
        if x in terlihat and x not in duplikat:
            duplikat.append(x)
        terlihat.add(x)
    return duplikat

random.seed(42)
data = [random.randint(0, 500) for _ in range(1000)]
t0 = time.time(); r1 = cari_duplikat_loop(data); t1 = time.time() - t0
t0 = time.time(); r2 = cari_duplikat_set(data); t2 = time.time() - t0
assert sorted(r1) == sorted(r2), "hasil kedua cara harus sama"
print(f"loop bersarang: {t1:.4f} detik, {len(r1)} duplikat")
print(f"set           : {t2:.6f} detik, {len(r2)} duplikat")
print(f"set {t1/max(t2, 1e-9):.0f}x lebih cepat")
