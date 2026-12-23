# Review 430 r3 - satu neuron 2 input dari nol (math saja).
import math
DATA = [((1, 1), 0), ((2, 1), 0), ((2, 3), 0), ((4, 3), 1), ((5, 4), 1), ((6, 5), 1)]
X = [(a / 6, b / 6) for (a, b), _ in DATA]  # normalisasi bagi 6
Y = [y for _, y in DATA]
def sigmoid(z): return 1 / (1 + math.exp(-z))
def latih(lr, epoch=100):
    w1 = w2 = b = 0.0; riwayat = {}
    for e in range(epoch + 1):
        p = [sigmoid(w1 * x1 + w2 * x2 + b) for x1, x2 in X]
        pc = [min(max(v, 1e-9), 1 - 1e-9) for v in p]
        loss = -sum(y * math.log(q) + (1 - y) * math.log(1 - q)
                    for y, q in zip(Y, pc)) / len(Y)
        if e in (0, 10, 50, 100): riwayat[e] = loss
        if e == epoch: break
        dz = [q - y for q, y in zip(p, Y)]
        gw1 = sum(d * x[0] for d, x in zip(dz, X)) / len(X)
        gw2 = sum(d * x[1] for d, x in zip(dz, X)) / len(X)
        gb = sum(dz) / len(dz)
        w1 -= lr * gw1; w2 -= lr * gw2; b -= lr * gb
    pred = [sigmoid(w1 * x1 + w2 * x2 + b) for x1, x2 in X]
    return w1, w2, b, riwayat, pred
for lr in (0.5, 0.01, 5.0):
    w1, w2, b, r, pred = latih(lr)
    benar = sum(1 for q, y in zip(pred, Y) if (q >= 0.5) == (y == 1))
    print(f"lr={lr}: loss " + " ".join(f"e{e}={r[e]:.4f}" for e in sorted(r))
          + f" w1={w1:.2f} w2={w2:.2f} b={b:.2f} benar={benar}/6")
    print("  prediksi:", [round(q, 3) for q in pred])
w1, w2, b, r, pred = latih(0.5)
assert r[100] < r[0]
assert sum(1 for q, y in zip(pred, Y) if (q >= 0.5) == (y == 1)) >= 5
print("430 r3 OK: lr 0,5 loss turun, >=5/6 benar")
