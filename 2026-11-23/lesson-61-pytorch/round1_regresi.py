# PyTorch TIDAK terinstal — regresi linear NumPy dengan gradien manual (konsep autograd)
import numpy as np
rng = np.random.default_rng(0)
X = rng.uniform(0, 10, 100); y = 2.5 * X + 4 + rng.normal(0, 1, 100)
w, b = 0.0, 0.0
lr = 0.01
for epoch in range(2000):
    pred = w * X + b
    err = pred - y
    w -= lr * (2 / len(X)) * np.sum(err * X)
    b -= lr * (2 / len(X)) * np.sum(err)
mse = float(np.mean((w * X + b - y) ** 2))
assert abs(w - 2.5) < 0.05 and abs(b - 4) < 0.2, (w, b)
print(f'L61R1 regresi: w={w:.3f} (target 2.5), b={b:.3f} (target 4.0), MSE={mse:.3f}')
print('L61R1 PASS')
