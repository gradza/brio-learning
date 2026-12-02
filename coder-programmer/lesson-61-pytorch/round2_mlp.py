# MLP dari nol (NumPy) — pengganti torch.nn: Linear + ReLU + softmax + backprop manual
import numpy as np
rng = np.random.default_rng(1)
n = 300
X = rng.normal(0, 1, (n, 2))
y = ((X[:, 0] ** 2 + X[:, 1] ** 2) > 1.5).astype(int)  # lingkaran: non-linear
Xtr, Xte, ytr, yte = X[:240], X[240:], y[:240], y[240:]
def relu(z): return np.maximum(0, z)
def softmax(z):
    e = np.exp(z - z.max(axis=1, keepdims=True)); return e / e.sum(axis=1, keepdims=True)
W1 = rng.normal(0, 0.5, (2, 16)); b1 = np.zeros(16)
W2 = rng.normal(0, 0.5, (16, 2)); b2 = np.zeros(2)
lr = 0.1
for epoch in range(300):
    h = relu(Xtr @ W1 + b1); p = softmax(h @ W2 + b2)
    loss = -np.mean(np.log(p[np.arange(len(ytr)), ytr] + 1e-9))
    dp = p.copy(); dp[np.arange(len(ytr)), ytr] -= 1; dp /= len(ytr)
    dW2 = h.T @ dp; db2 = dp.sum(0)
    dh = dp @ W2.T; dh[h <= 0] = 0
    dW1 = Xtr.T @ dh; db1 = dh.sum(0)
    W1 -= lr * dW1; b1 -= lr * db1; W2 -= lr * dW2; b2 -= lr * db2
def acc(X_, y_):
    h = relu(X_ @ W1 + b1); return float(np.mean(np.argmax(softmax(h @ W2 + b2), 1) == y_))
print(f'L61R2 MLP 2->16->2, loss akhir={loss:.3f}, akurasi latih={acc(Xtr, ytr):.3f}, uji={acc(Xte, yte):.3f}')
assert acc(Xte, yte) > 0.85
print('L61R2 PASS')
