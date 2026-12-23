# Review 430 r2 - neuron belajar sendiri via penurunan gradien (Python murni).
import math
X, Y = [-2, -1, 1, 2], [0, 0, 1, 1]
def sigmoid(z): return 1 / (1 + math.exp(-z))
def latih(lr, epoch=200):
    w = b = 0.0; riwayat = {}
    for e in range(epoch):
        p = [sigmoid(w * x + b) for x in X]
        pc = [min(max(v, 1e-9), 1 - 1e-9) for v in p]
        loss = -sum(y * math.log(q) + (1 - y) * math.log(1 - q)
                    for y, q in zip(Y, pc)) / len(Y)
        if e in (0, 10, 50, 199): riwayat[e] = loss
        dz = [q - y for q, y in zip(p, Y)]
        dw = sum(d * x for d, x in zip(dz, X)) / len(X)
        db = sum(dz) / len(dz)
        w -= lr * dw; b -= lr * db
    return w, b, riwayat
for lr in (0.5, 0.05, 3.0):
    w, b, r = latih(lr)
    print(f"lr={lr}: loss " + " ".join(f"e{e}={r[e]:.4f}" for e in sorted(r))
          + f" w={w:.3f} b={b:.4f} pred=" + str([round(sigmoid(w*x+b),3) for x in X]))
w, b, r = latih(0.5)
assert r[199] < 0.2 and sigmoid(w * -2 + b) < 0.2 and sigmoid(w * 2 + b) > 0.8
assert w > 0 and abs(b) < 0.05
print(f"x=0 -> {sigmoid(b):.3f}; x=3 -> {sigmoid(w*3+b):.3f}")
print("430 r2 OK: loss akhir <0.2, prediksi ujung benar, w positif, b~0")
