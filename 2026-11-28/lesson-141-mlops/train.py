"""Latih klasifikasi sederhana tanpa sklearn (stdlib):
k-NN (k=3) pada data bunga sintetis 2 fitur, simpan model ke model.pkl."""
import pickle, random
random.seed(7)
# 2 kelas: 0 = setosa-like (kelopak kecil), 1 = virginica-like (besar)
train = []
for _ in range(40):
    train.append(((round(random.uniform(1.0, 1.9), 2), round(random.uniform(0.1, 0.5), 2)), 0))
    train.append(((round(random.uniform(4.5, 6.0), 2), round(random.uniform(1.8, 2.5), 2)), 1))

def predict_one(model, x, k=3):
    d = sorted(((abs(a - x[0]) + abs(b - x[1]), y) for (a, b), y in model))
    votes = [y for _, y in d[:k]]
    return max(set(votes), key=votes.count)

test = [((1.4, 0.2), 0), ((5.1, 2.0), 1), ((1.7, 0.4), 0), ((5.8, 2.2), 1), ((4.9, 1.9), 1)]
benar = sum(predict_one(train, x) == y for x, y in test)
print(f"Akurasi 5 data uji: {benar}/5")
with open("model.pkl", "wb") as f:
    pickle.dump(train, f)
print("Model tersimpan: model.pkl")
