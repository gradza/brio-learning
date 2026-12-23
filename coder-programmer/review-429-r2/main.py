# Review 429 r2 - akurasi menipu di data tak seimbang.
# sklearn tidak tersedia: dataset sintetis 95/5 + logistic regression manual
# (gradient descent) sebagai pengganti jujur make_classification/LogisticRegression.
import math, random
random.seed(42)
def buat_data(n=2000, rasio_positif=0.05):
    n_pos = int(n * rasio_positif)  # tepat 100 positif / 1900 negatif (95/5)
    data = []
    for y, jumlah in ((1, n_pos), (0, n - n_pos)):
        mu = 1.1 if y else 0.0
        for _ in range(jumlah):
            data.append(([random.gauss(mu, 1.0), random.gauss(mu * 0.7, 1.0)], y))
    random.shuffle(data)
    return data
data = buat_data()
pos = [d for d in data if d[1] == 1]; neg = [d for d in data if d[1] == 0]
random.shuffle(pos); random.shuffle(neg)
def belah(xs): k = int(len(xs) * 0.8); return xs[:k], xs[k:]  # stratified 80/20
pos_tr, pos_te = belah(pos); neg_tr, neg_te = belah(neg)
latih, uji = pos_tr + neg_tr, pos_te + neg_te
random.shuffle(latih)
print(f"total={len(data)} positif={len(pos)} ({len(pos)/len(data):.1%}) latih={len(latih)} uji={len(uji)}")

def metrik(pred, asli):
    tp = sum(1 for p, y in zip(pred, asli) if p == 1 and y == 1)
    fp = sum(1 for p, y in zip(pred, asli) if p == 1 and y == 0)
    fn = sum(1 for p, y in zip(pred, asli) if p == 0 and y == 1)
    tn = sum(1 for p, y in zip(pred, asli) if p == 0 and y == 0)
    acc = (tp + tn) / len(asli)
    prec = tp / (tp + fp) if tp + fp else 0.0
    rec = tp / (tp + fn) if tp + fn else 0.0
    f1 = 2 * prec * rec / (prec + rec) if prec + rec else 0.0
    return acc, prec, rec, f1, (tp, fp, fn, tn)

def latih_logistik(balanced=False, epoch=300, lr=0.1):
    # standardisasi dari data latih
    mu = [sum(x[j] for x, _ in latih) / len(latih) for j in range(2)]
    sd = [math.sqrt(sum((x[j] - mu[j]) ** 2 for x, _ in latih) / len(latih)) for j in range(2)]
    Z = [([(x[j] - mu[j]) / sd[j] for j in range(2)], y) for x, y in latih]
    w, b = [0.0, 0.0], 0.0
    n_pos = sum(y for _, y in Z); n = len(Z)
    bobot = {1: n / (2 * n_pos), 0: n / (2 * (n - n_pos))} if balanced else {1: 1.0, 0: 1.0}
    for _ in range(epoch):
        gw, gb, tot = [0.0, 0.0], 0.0, 0.0
        for x, y in Z:
            p = 1 / (1 + math.exp(-(w[0] * x[0] + w[1] * x[1] + b)))
            d = (p - y) * bobot[y]; tot += bobot[y]
            gw[0] += d * x[0]; gw[1] += d * x[1]; gb += d
        w = [w[j] - lr * gw[j] / tot for j in range(2)]; b -= lr * gb / tot
    def prediksi(dataset):
        out = []
        for x, _ in dataset:
            z = [(x[j] - mu[j]) / sd[j] for j in range(2)]
            p = 1 / (1 + math.exp(-(w[0] * z[0] + w[1] * z[1] + b)))
            out.append(1 if p >= 0.5 else 0)
        return out
    return prediksi

asli = [y for _, y in uji]
hasil = {}
hasil["Dummy most_frequent"] = metrik([0] * len(uji), asli)
hasil["Logistik biasa"] = metrik(latih_logistik(False)(uji), asli)
hasil["Logistik balanced"] = metrik(latih_logistik(True)(uji), asli)
print(f"{'model':22} {'akurasi':>8} {'precision':>10} {'recall':>8} {'F1':>6}  confusion(tp,fp,fn,tn)")
for nama, (acc, prec, rec, f1, cm) in hasil.items():
    print(f"{nama:22} {acc:8.3f} {prec:10.3f} {rec:8.3f} {f1:6.3f}  {cm}")
d, biasa, bal = hasil.values()
assert d[2] == 0.0 and d[3] == 0.0 and d[0] > 0.90   # akurasi tinggi, recall/F1 nol
assert bal[2] > biasa[2]                              # balanced menaikkan recall
print("KESIMPULAN: bila melewatkan positif jauh lebih merugikan, pilih logistik")
print("balanced: recall/F1 kelas positif jadi dasar, bukan akurasi. Trade-off-nya")
print("precision turun (lebih banyak alarm palsu) dan akurasi total bisa ikut turun.")
print("429 r2 OK")
