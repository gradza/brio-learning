# KNN dari nol stdlib (sklearn absen): dataset sintetis deterministik,
# split stratified 60/20/20, scaler fit hanya data latih, pilih k via validasi,
# uji sekali. Label bising 5% meniru flip_y.
import math, random
random.seed(42)
data = []
for i in range(800):
    y = i % 2
    x = [random.gauss(1.2 if y else -1.2, 1) if j < 5 else random.gauss(0, 1) for j in range(15)]
    if random.random() < 0.05: y = 1 - y
    data.append((x, y))
latih, valid, uji = [], [], []
for kelas in (0, 1):
    grup = [d for d in data if d[1] == kelas]; random.shuffle(grup)
    n = len(grup); latih += grup[:int(.6*n)]; valid += grup[int(.6*n):int(.8*n)]; uji += grup[int(.8*n):]
mu = [sum(x[j] for x, _ in latih)/len(latih) for j in range(15)]
sd = [math.sqrt(sum((x[j]-mu[j])**2 for x, _ in latih)/len(latih)) or 1 for j in range(15)]
def skala(ds): return [([(x[j]-mu[j])/sd[j] for j in range(15)], y) for x, y in ds]
latih, valid, uji = skala(latih), skala(valid), skala(uji)
def akurasi(k, ds):
    benar = 0
    for x, y in ds:
        tetangga = sorted(latih, key=lambda d: sum((a-b)**2 for a, b in zip(d[0], x)))[:k]
        pred = 1 if sum(d[1] for d in tetangga) * 2 > k else 0
        benar += pred == y
    return benar/len(ds)
tabel = {}
for k in (1, 3, 5, 11, 21, 51):
    tabel[k] = (akurasi(k, latih), akurasi(k, valid))
    print(f"k={k:2d} latih={tabel[k][0]:.3f} validasi={tabel[k][1]:.3f} selisih={tabel[k][0]-tabel[k][1]:.3f}")
k_terbaik = max(tabel, key=lambda k: tabel[k][1])
skor_uji = akurasi(k_terbaik, uji)
print(f"dipilih k={k_terbaik} dari validasi saja; akurasi uji sekali={skor_uji:.3f}")
assert tabel[1][0] > tabel[51][0], "k kecil menghafal latih"
assert 0.7 < skor_uji < 1.0
print("557-r2 PASS")
