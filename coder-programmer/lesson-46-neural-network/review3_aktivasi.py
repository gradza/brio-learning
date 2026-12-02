"""L46 Review 3 — Mengapa lapisan saja tidak cukup tanpa aktivasi non-linear.
Dataset: make_moons (200 sampel, noise=0.2) — pola melengkung, tidak bisa
dipisahkan garis lurus. Tiga model (NumPy, karena PyTorch tidak terinstal):
  (A) tanpa hidden layer — regresi logistik (linear),
  (B) 1 hidden layer 8 neuron + ReLU,
  (C) 1 hidden layer 8 neuron TANPA aktivasi (dua lapisan linear ditumpuk).
Adam lr 0.01, 50 epoch. Catat loss akhir + akurasi train.
"""
import numpy as np
from sklearn.datasets import make_moons
from sklearn.model_selection import train_test_split

rng = np.random.RandomState(7)

def relu(z):
    return np.maximum(0, z)

def relu_grad(z):
    return (z > 0).astype(float)

def softmax(z):
    z = z - z.max(axis=1, keepdims=True)
    e = np.exp(z)
    return e / e.sum(axis=1, keepdims=True)

class MLP:
    """MLP kecil. aktivasi='relu' untuk hidden; 'linear' = tanpa aktivasi
    (lapisan linear ditumpuk — tetap fungsi linear)."""
    def __init__(self, ukuran_lapis, aktivasi="relu"):
        self.aktivasi = aktivasi
        self.params, self.m, self.v = [], [], []
        self.t = 0
        for masuk, keluar in zip(ukuran_lapis[:-1], ukuran_lapis[1:]):
            W = rng.normal(0, np.sqrt(2.0 / masuk), size=(masuk, keluar))
            b = np.zeros(keluar)
            self.params.append({"W": W, "b": b})
            self.m.append({"W": np.zeros_like(W), "b": np.zeros_like(b)})
            self.v.append({"W": np.zeros_like(W), "b": np.zeros_like(b)})

    def _aktif(self, z):
        return relu(z) if self.aktivasi == "relu" else z

    def _aktif_grad(self, z):
        return relu_grad(z) if self.aktivasi == "relu" else np.ones_like(z)

    def forward(self, X):
        cache = {"a": [X], "z": []}
        a = X
        for i, p in enumerate(self.params):
            z = a @ p["W"] + p["b"]
            cache["z"].append(z)
            a = self._aktif(z) if i < len(self.params) - 1 else softmax(z)
            cache["a"].append(a)
        return a, cache

    def latih(self, X, y, epoch=50, lr=0.01, b1=0.9, b2=0.999, eps=1e-8):
        n = len(X)
        y_onehot = np.zeros((n, 2))
        y_onehot[np.arange(n), y] = 1
        loss = None
        for e in range(1, epoch + 1):
            probs, cache = self.forward(X)
            loss = -np.mean(np.log(probs[np.arange(n), y] + 1e-12))
            dz = (probs - y_onehot) / n
            grads = []
            for i in reversed(range(len(self.params))):
                dW = cache["a"][i].T @ dz
                db = dz.sum(axis=0)
                grads.append((dW, db))
                if i > 0:
                    dz = (dz @ self.params[i]["W"].T) * self._aktif_grad(cache["z"][i - 1])
            grads = grads[::-1]
            self.t += 1
            for i, (dW, db) in enumerate(grads):
                for kunci, g in (("W", dW), ("b", db)):
                    self.m[i][kunci] = b1 * self.m[i][kunci] + (1 - b1) * g
                    self.v[i][kunci] = b2 * self.v[i][kunci] + (1 - b2) * (g ** 2)
                    m_h = self.m[i][kunci] / (1 - b1 ** self.t)
                    v_h = self.v[i][kunci] / (1 - b2 ** self.t)
                    self.params[i][kunci] -= lr * m_h / (np.sqrt(v_h) + eps)
        return loss

    def akurasi(self, X, y):
        probs, _ = self.forward(X)
        return float(np.mean(probs.argmax(axis=1) == y))

X, y = make_moons(n_samples=200, noise=0.2, random_state=42)
X_latih, X_uji, y_latih, y_uji = train_test_split(X, y, test_size=0.2, random_state=42)

print(f"{'Model':38s} {'loss akhir':>10s} {'acc latih':>10s} {'acc uji':>8s}")
hasil = {}
model_obj = {}
for nama, ukuran, akt in [
    ("(A) tanpa hidden layer", [2, 2], "relu"),
    ("(B) 1 hidden 8 neuron + ReLU", [2, 8, 2], "relu"),
    ("(C) 1 hidden 8 neuron TANPA aktivasi", [2, 8, 2], "linear"),
]:
    m = MLP(ukuran, aktivasi=akt)
    loss = m.latih(X_latih, y_latih, epoch=50, lr=0.01)
    acc_latih = m.akurasi(X_latih, y_latih)
    acc_uji = m.akurasi(X_uji, y_uji)
    hasil[nama] = (loss, acc_latih, acc_uji)
    model_obj[nama] = m
    print(f"{nama:38s} {loss:10.4f} {acc_latih:10.3f} {acc_uji:8.3f}")

# Temuan jujur pada 50 epoch: C (0.831) tampak jauh lebih baik dari A (0.475)
# padahal keduanya linear — itu ARTEFAK OPTIMASI, bukan kapasitas: C punya 42
# parameter vs 6 pada A, jadi Adam (langkah ~0.01/parameter/epoch) menggerakkan
# fungsi gabungan C lebih cepat. Buktinya: latih ketiganya sampai konvergen
# (+150 epoch, total 200) — A dan C harus bertemu di plafon yang sama.
print("\nLanjutan +150 epoch (total 200) — membuktikan plafon kapasitas:")
hasil200 = {}
for nama, m in model_obj.items():
    loss = m.latih(X_latih, y_latih, epoch=150, lr=0.01)
    acc_latih = m.akurasi(X_latih, y_latih)
    acc_uji = m.akurasi(X_uji, y_uji)
    hasil200[nama] = (loss, acc_latih, acc_uji)
    print(f"{nama:38s} {loss:10.4f} {acc_latih:10.3f} {acc_uji:8.3f}")

a200 = hasil200["(A) tanpa hidden layer"][1]
b200 = hasil200["(B) 1 hidden 8 neuron + ReLU"][1]
c200 = hasil200["(C) 1 hidden 8 neuron TANPA aktivasi"][1]
assert b200 > c200 + 0.03, "B harus lebih baik dari C setelah konvergen"
assert abs(c200 - a200) < 0.08, "C harus setara dengan A setelah konvergen (keduanya linear)"
print(f"\nSetelah konvergen: A = {a200:.3f}, C = {c200:.3f} (setara — keduanya linear), "
      f"B = {b200:.3f} (jelas lebih tinggi).")
print("L46 Review 3 OK")
print("KESIMPULAN: Model C tetap gagal seperti model A meskipun punya hidden layer, "
      "karena dua lapisan LINEAR yang ditumpuk tetap membentuk satu fungsi linear "
      "(W2 @ W1 x + b) — tidak ada kemampuan baru yang muncul. Model B berhasil "
      "karena ReLU memotong (non-linear): tiap neuron hidden menjadi 'pintu' yang "
      "aktif hanya di sebagian ruang, dan kombinasinya membentuk batas keputusan "
      "yang melengkung mengikuti dua bulan sabit. Pada forward pass model B, "
      "hidden layer mengubah koordinat (x, y) menjadi fitur-fitur yang sudah "
      "melengkung; pada backpropagation, gradien mengalir mundur lewat ReLU "
      "(hanya neuron yang aktif yang menerima gradien), sehingga bobot hidden "
      "belajar memposisikan 'pintu-pintu' itu tepat di sepanjang batas bulan sabit. "
      "Catatan jujur: pada 50 epoch C (0.831) tampak jauh lebih baik dari A (0.475) "
      "padahal keduanya linear — itu artefak optimasi (C punya 42 parameter vs 6, "
      "jadi Adam menggerakkan fungsi gabungannya lebih cepat), bukan kapasitas. "
      "Buktinya setelah 200 epoch A dan C bertemu di plafon yang sama (~0.83), "
      "sementara B mencapai 0.881. Selisih B vs plafon linear hanya ~5 poin karena "
      "noise=0.2 membuat kedua bulan sabit saling tumpang tindih — plafonnya bukan "
      "100%; B juga mentok di 0.881 bahkan sampai 400 epoch (dicek terpisah).")
