"""L46 Review 2 — Kapasitas neural network: Model A (1 hidden, 4 neuron) vs
Model B (2 hidden, 16+8 neuron) pada make_circles (data non-linear).
PyTorch TIDAK terinstal di VM ini, jadi kedua model diimplementasikan dari nol
di NumPy: forward + backpropagation manual + optimizer Adam + CrossEntropyLoss.
Data: make_circles(n_samples=600, factor=0.5, noise=0.1), split 80/20.
Latih 40 epoch, Adam lr 0.01, catat loss + akurasi latih/uji tiap 10 epoch.
"""
import numpy as np
from sklearn.datasets import make_circles
from sklearn.model_selection import train_test_split

rng = np.random.RandomState(42)

def relu(z):
    return np.maximum(0, z)

def relu_grad(z):
    return (z > 0).astype(float)

def softmax(z):
    z = z - z.max(axis=1, keepdims=True)
    e = np.exp(z)
    return e / e.sum(axis=1, keepdims=True)

class MLP:
    """MLP kecil: ReLU di hidden, softmax di output, Adam, CrossEntropy."""
    def __init__(self, ukuran_lapis):
        self.params = []
        self.m = []  # Adam: momen pertama
        self.v = []  # Adam: momen kedua
        self.t = 0
        for masuk, keluar in zip(ukuran_lapis[:-1], ukuran_lapis[1:]):
            # Inisialisasi He (bukan nol — lihat penjelasan di NOTES)
            W = rng.normal(0, np.sqrt(2.0 / masuk), size=(masuk, keluar))
            b = np.zeros(keluar)
            self.params.append({"W": W, "b": b})
            self.m.append({"W": np.zeros_like(W), "b": np.zeros_like(b)})
            self.v.append({"W": np.zeros_like(W), "b": np.zeros_like(b)})

    def forward(self, X):
        cache = {"a": [X]}
        a = X
        for i, p in enumerate(self.params):
            z = a @ p["W"] + p["b"]
            if i < len(self.params) - 1:
                a = relu(z)
                cache.setdefault("z", []).append(z)
            else:
                a = softmax(z)
            cache["a"].append(a)
        return a, cache

    def latih(self, X, y, epoch=40, lr=0.01, b1=0.9, b2=0.999, eps=1e-8):
        n = len(X)
        y_onehot = np.zeros((n, 2))
        y_onehot[np.arange(n), y] = 1
        riwayat = []
        for e in range(1, epoch + 1):
            probs, cache = self.forward(X)
            loss = -np.mean(np.log(probs[np.arange(n), y] + 1e-12))
            # --- backpropagation ---
            dz = (probs - y_onehot) / n  # grad CrossEntropy+softmax
            grads = []
            for i in reversed(range(len(self.params))):
                a_prev = cache["a"][i]
                dW = a_prev.T @ dz
                db = dz.sum(axis=0)
                grads.append((dW, db))
                if i > 0:
                    da = dz @ self.params[i]["W"].T
                    dz = da * relu_grad(cache["z"][i - 1])
            grads = grads[::-1]
            # --- Adam ---
            self.t += 1
            for i, (dW, db) in enumerate(grads):
                for kunci, g in (("W", dW), ("b", db)):
                    self.m[i][kunci] = b1 * self.m[i][kunci] + (1 - b1) * g
                    self.v[i][kunci] = b2 * self.v[i][kunci] + (1 - b2) * (g ** 2)
                    m_h = self.m[i][kunci] / (1 - b1 ** self.t)
                    v_h = self.v[i][kunci] / (1 - b2 ** self.t)
                    self.params[i][kunci] -= lr * m_h / (np.sqrt(v_h) + eps)
            if e % 10 == 0 or e == 1:
                riwayat.append((e, loss,
                                self.akurasi(X, y),
                                self.akurasi(X_uji, y_uji)))
        return riwayat

    def akurasi(self, X, y):
        probs, _ = self.forward(X)
        return float(np.mean(probs.argmax(axis=1) == y))

X, y = make_circles(n_samples=600, factor=0.5, noise=0.1, random_state=42)
X_latih, X_uji, y_latih, y_uji = train_test_split(X, y, test_size=0.2, random_state=42)

print("Model A: 1 hidden layer, 4 neuron")
model_a = MLP([2, 4, 2])
for e, loss, acc_latih, acc_uji in model_a.latih(X_latih, y_latih, epoch=40, lr=0.01):
    print(f"  epoch {e:2d}: loss {loss:.4f} | latih {acc_latih:.3f} | uji {acc_uji:.3f}")
acc_a = model_a.akurasi(X_uji, y_uji)

print("Model B: 2 hidden layer, 16 + 8 neuron")
model_b = MLP([2, 16, 8, 2])
for e, loss, acc_latih, acc_uji in model_b.latih(X_latih, y_latih, epoch=40, lr=0.01):
    print(f"  epoch {e:2d}: loss {loss:.4f} | latih {acc_latih:.3f} | uji {acc_uji:.3f}")
acc_b = model_b.akurasi(X_uji, y_uji)

print(f"\nAkurasi uji akhir (40 epoch): A = {acc_a:.3f}, B = {acc_b:.3f}")
assert acc_b > acc_a, "Model B harus lebih baik dari A pada pola lingkaran"
# Temuan jujur: setelah 40 epoch KEDUA model masih belajar (loss masih turun) —
# 40 epoch belum cukup untuk konvergensi penuh. Lanjutan (di luar spesifikasi
# latihan, hanya untuk membuktikan kapasitas): latih Model B 80 epoch lagi.
print("\nLanjutan Model B +80 epoch (total 120) — membuktikan kapasitas, bukan bagian latihan:")
for e, loss, acc_latih, acc_uji in model_b.latih(X_latih, y_latih, epoch=80, lr=0.01):
    if e % 20 == 0:
        print(f"  epoch +{e:2d}: loss {loss:.4f} | latih {acc_latih:.3f} | uji {acc_uji:.3f}")
acc_b_120 = model_b.akurasi(X_uji, y_uji)
print(f"Akurasi uji Model B setelah 120 epoch: {acc_b_120:.3f}")
assert acc_b_120 >= 0.90, "Model B dengan latih cukup harus menguasai pola lingkaran (>= 0.90)"
print("L46 Review 2 OK")
print("PENJELASAN: Model A hanya punya 4 neuron di satu lapisan tersembunyi — "
      "kapasitasnya terlalu kecil untuk membentuk batas keputusan berbentuk "
      "lingkaran (pola non-linear), jadi ia underfit. Model B dengan 16+8 neuron "
      "di dua lapisan bisa menyusun batas melengkung dari potongan-potongan ReLU. "
      "Risiko: lapisan terlalu besar / dilatih terlalu lama -> overfitting "
      "(menghafal noise). Backpropagation memperbarui bobot lewat aturan rantai: "
      "gradien loss mengalir mundur dari lapisan akhir ke lapisan awal, sehingga "
      "lapisan awal belajar fitur dasar (tepi/bentuk) dan lapisan akhir belajar "
      "kombinasinya. Inisialisasi nol dilarang karena semua neuron di satu lapisan "
      "menerima gradien identik dan belajar fitur yang sama (symmetry breaking gagal).")
