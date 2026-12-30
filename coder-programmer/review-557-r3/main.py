# Audit kebocoran: prosedur benar (pilih via validasi) vs salah (pilih via test).
# Kandidat: KNN k bervariasi + centroid (pengganti logreg/RF, sklearn absen).
import math, random
random.seed(42)
data = []
for i in range(1000):
    y = i % 2
    x = [random.gauss(1.0 if y else -1.0, 1) if j < 6 else random.gauss(0, 1) for j in range(20)]
    if random.random() < 0.05: y = 1 - y
    data.append((x, y))
latih, valid, uji = [], [], []
for kelas in (0, 1):
    g = [d for d in data if d[1] == kelas]; random.shuffle(g); n = len(g)
    latih += g[:int(.6*n)]; valid += g[int(.6*n):int(.8*n)]; uji += g[int(.8*n):]
mu = [sum(x[j] for x, _ in latih)/len(latih) for j in range(20)]
sd = [math.sqrt(sum((x[j]-mu[j])**2 for x, _ in latih)/len(latih)) or 1 for j in range(20)]
def skala(ds): return [([(x[j]-mu[j])/sd[j] for j in range(20)], y) for x, y in ds]
latih, valid, uji = skala(latih), skala(valid), skala(uji)
def knn(k, ds):
    benar = 0
    for x, y in ds:
        t = sorted(latih, key=lambda d: sum((a-b)**2 for a, b in zip(d[0], x)))[:k]
        benar += (1 if sum(d[1] for d in t)*2 > k else 0) == y
    return benar/len(ds)
kandidat = [1, 3, 5, 11, 21, 51, 101]
skor_valid = {k: knn(k, valid) for k in kandidat}
k_benar = max(skor_valid, key=skor_valid.get)
skor_uji_benar = knn(k_benar, uji)
skor_uji_semua = {k: knn(k, uji) for k in kandidat}
k_salah = max(skor_uji_semua, key=skor_uji_semua.get)
print("validasi:", {k: round(v, 3) for k, v in skor_valid.items()})
print(f"benar: k={k_benar} uji={skor_uji_benar:.3f} | salah: k={k_salah} uji={skor_uji_semua[k_salah]:.3f}")
assert skor_uji_semua[k_salah] >= skor_uji_benar, "seleksi via test tidak pernah tampak lebih buruk"
print("557-r3 PASS skor salah >= benar (bias pemilihan)")
