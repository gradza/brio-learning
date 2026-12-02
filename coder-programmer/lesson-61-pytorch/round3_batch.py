# DataLoader mini-batch + train/val split + early stopping (konsep PyTorch, NumPy)
import numpy as np
rng = np.random.default_rng(2)
X = rng.normal(0, 1, (400, 4)); y = (X[:, 0] + X[:, 1] > 0).astype(int)
Xtr, Xva = X[:320], X[320:]; ytr, yva = y[:320], y[320:]
W = rng.normal(0, 0.1, (4, 1)); b = np.zeros(1)
def sig(z): return 1 / (1 + np.exp(-z))
best, sabar, berhenti = 1e9, 0, None
for epoch in range(200):
    idx = rng.permutation(len(Xtr))
    for i in range(0, len(Xtr), 32):  # batch 32
        j = idx[i:i+32]; p = sig(Xtr[j] @ W + b); g = p - ytr[j].reshape(-1, 1)
        W -= 0.5 * Xtr[j].T @ g / len(j); b -= 0.5 * g.mean()
    pva = sig(Xva @ W + b); loss = float(-np.mean(yva * np.log(pva + 1e-9) + (1 - yva) * np.log(1 - pva + 1e-9)))
    if loss < best - 1e-4: best, sabar = loss, 0
    else:
        sabar += 1
        if sabar >= 10: berhenti = epoch; break
acc = float(np.mean((sig(Xva @ W + b).ravel() > 0.5) == yva))
print(f'L61R3 batch 32, early stopping di epoch {berhenti}, val loss terbaik={best:.4f}, akurasi val={acc:.3f}')
assert acc > 0.9
print('L61R3 PASS')
