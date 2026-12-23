# Review 429 r3 - jebakan akurasi: latih/validasi/uji 60/20/20 stratified.
# sklearn tidak tersedia: dataset sintetis 10 fitur (5 informatif) 95/5 flip_y~2%
# + logistic regression manual; scaler di-fit HANYA dari data latih (anti bocor).
import math, random
random.seed(42)
N, N_POS, FITUR, INFORMATIF = 2000, 100, 10, 5
data = []
for y, jumlah in ((1, N_POS), (0, N - N_POS)):
    for _ in range(jumlah):
        x = [random.gauss(1.0 if (y and j < INFORMATIF) else 0.0, 1.0) for j in range(FITUR)]
        label = 1 - y if random.random() < 0.02 else y  # flip_y=0.02
        data.append((x, label))
pos = [d for d in data if d[1] == 1]; neg = [d for d in data if d[1] == 0]
random.shuffle(pos); random.shuffle(neg)
def bagi3(xs):
    a, b = int(len(xs) * 0.6), int(len(xs) * 0.8)
    return xs[:a], xs[a:b], xs[b:]
p_tr, p_va, p_te = bagi3(pos); n_tr, n_va, n_te = bagi3(neg)
latih, validasi, uji = p_tr + n_tr, p_va + n_va, p_te + n_te
random.shuffle(latih)
print(f"latih={len(latih)} validasi={len(validasi)} uji={len(uji)} "
      f"positif latih/val/uji={len(p_tr)}/{len(p_va)}/{len(p_te)}")
assert len(latih) + len(validasi) + len(uji) == 2000
assert abs(len(latih) - 1200) <= 2 and abs(len(validasi) - 400) <= 2  # stratified, flip_y menggeser hitungan kelas

mu = [sum(x[j] for x, _ in latih) / len(latih) for j in range(FITUR)]  # scaler dari latih saja
sd = [math.sqrt(sum((x[j] - mu[j]) ** 2 for x, _ in latih) / len(latih)) for j in range(FITUR)]
def skala(ds): return [([(x[j] - mu[j]) / sd[j] for j in range(FITUR)], y) for x, y in ds]

def latih_logistik(balanced=False, epoch=250, lr=0.1):
    Z = skala(latih); w, b = [0.0] * FITUR, 0.0
    n_pos = sum(y for _, y in Z); n = len(Z)
    bobot = {1: n / (2 * n_pos), 0: n / (2 * (n - n_pos))} if balanced else {1: 1.0, 0: 1.0}
    for _ in range(epoch):
        gw, gb, tot = [0.0] * FITUR, 0.0, 0.0
        for x, y in Z:
            p = 1 / (1 + math.exp(-(sum(w[j] * x[j] for j in range(FITUR)) + b)))
            d = (p - y) * bobot[y]; tot += bobot[y]; gb += d
            for j in range(FITUR): gw[j] += d * x[j]
        w = [w[j] - lr * gw[j] / tot for j in range(FITUR)]; b -= lr * gb / tot
    def prediksi(ds):
        return [1 if 1 / (1 + math.exp(-(sum(w[j] * x[j] for j in range(FITUR)) + b))) >= 0.5 else 0
                for x, _ in skala(ds)]
    return prediksi

def metrik(pred, ds):
    asli = [y for _, y in ds]
    tp = sum(1 for p, y in zip(pred, asli) if p == 1 and y == 1)
    fp = sum(1 for p, y in zip(pred, asli) if p == 1 and y == 0)
    fn = sum(1 for p, y in zip(pred, asli) if p == 0 and y == 1)
    tn = sum(1 for p, y in zip(pred, asli) if p == 0 and y == 0)
    prec = tp / (tp + fp) if tp + fp else 0.0
    rec = tp / (tp + fn) if tp + fn else 0.0
    f1 = 2 * prec * rec / (prec + rec) if prec + rec else 0.0
    return (tp + tn) / len(asli), prec, rec, f1, (tp, fp, fn, tn)

model = {"Dummy": lambda ds: [0] * len(ds),
         "Logistik": latih_logistik(False),
         "Logistik balanced": latih_logistik(True)}
print("VALIDASI:")
val = {}
for nama, f in model.items():
    val[nama] = metrik(f(validasi), validasi)
    acc, prec, rec, f1, cm = val[nama]
    print(f"  {nama:20} acc={acc:.3f} prec={prec:.3f} rec={rec:.3f} F1={f1:.3f} cm={cm}")
terpilih = max(val, key=lambda n: (val[n][3], val[n][2]))  # F1 lalu recall, bukan akurasi
print(f"terpilih dari validasi: {terpilih}")
acc, prec, rec, f1, cm = metrik(model[terpilih](uji), uji)
dacc, _, drec, df1, dcm = metrik(model["Dummy"](uji), uji)
print(f"UJI (sekali): {terpilih} acc={acc:.3f} prec={prec:.3f} rec={rec:.3f} F1={f1:.3f} cm={cm}")
print(f"UJI dummy:    acc={dacc:.3f} rec={drec:.3f} F1={df1:.3f} cm={dcm}")
assert val["Dummy"][2] == 0.0 and val["Dummy"][0] > 0.9
assert f1 > df1 and rec > drec
print("429 r3 OK")
