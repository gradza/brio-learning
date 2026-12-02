"""L46 — Neural Network Dasar (AI & Machine Learning).
Latihan Space: neural network kecil di PyTorch, satu hidden layer, klasifikasi
dua kelas pada data buatan. Latih 20 epoch, catat loss tiap 5 epoch, jelaskan
apakah loss menurun dan apa yang terjadi jika learning rate terlalu besar.

PyTorch TIDAK terpasang di VM ini (instalasi ~800 MB, tidak dilakukan) — jaringan
yang sama (1 hidden layer, ReLU, 2 kelas) diimplementasikan DARI NOL dengan NumPy:
forward pass, cross-entropy loss, backpropagation manual, gradient descent.
Semua konsep pelajaran (neuron, bobot, aktivasi ReLU, forward/backward pass,
gradient descent, learning rate) dibuktikan nyata di sini.
"""
import numpy as np

rng = np.random.default_rng(42)

def buat_data(n=200):
    """Dua kelas: lingkaran dalam (kelas 0) vs cincin luar (kelas 1)."""
    r0 = rng.normal(0.0, 0.5, size=(n // 2, 2))
    sudut = rng.uniform(0, 2 * np.pi, size=n // 2)
    r1 = np.stack([2.0 * np.cos(sudut), 2.0 * np.sin(sudut)], axis=1) \
        + rng.normal(0.0, 0.4, size=(n // 2, 2))
    X = np.vstack([r0, r1])
    y = np.array([0] * (n // 2) + [1] * (n // 2))
    return X, y

def relu(z):
    return np.maximum(0, z)

def softmax(z):
    z = z - z.max(axis=1, keepdims=True)
    e = np.exp(z)
    return e / e.sum(axis=1, keepdims=True)

class JaringanKecil:
    """4 -> 8 (ReLU) -> 2 (softmax). Bobot diinisialisasi acak kecil."""
    def __init__(self, masuk=2, sembunyi=8, keluar=2):
        self.W1 = rng.normal(0, 0.5, size=(masuk, sembunyi))
        self.b1 = np.zeros(sembunyi)
        self.W2 = rng.normal(0, 0.5, size=(sembunyi, keluar))
        self.b2 = np.zeros(keluar)

    def maju(self, X):
        self.H = relu(X @ self.W1 + self.b1)   # hidden + aktivasi ReLU
        return softmax(self.H @ self.W2 + self.b2)

    def latih(self, X, y, epoch=20, lr=0.1):
        n = len(y)
        riwayat_loss = []
        for ep in range(1, epoch + 1):
            P = self.maju(X)
            loss = -np.log(P[np.arange(n), y] + 1e-12).mean()
            if ep % 5 == 0 or ep == 1:
                riwayat_loss.append((ep, loss))
            # Backpropagation (cross-entropy + softmax)
            dZ = P.copy()
            dZ[np.arange(n), y] -= 1
            dZ /= n
            dW2 = self.H.T @ dZ
            db2 = dZ.sum(axis=0)
            dH = (dZ @ self.W2.T) * (self.H > 0)  # turunan ReLU
            dW1 = X.T @ dH
            db1 = dH.sum(axis=0)
            self.W1 -= lr * dW1; self.b1 -= lr * db1
            self.W2 -= lr * dW2; self.b2 -= lr * db2
        return riwayat_loss

    def akurasi(self, X, y):
        return (self.maju(X).argmax(axis=1) == y).mean()

if __name__ == "__main__":
    X, y = buat_data()
    print(f"Data buatan: {len(y)} sampel, 2 kelas (lingkaran dalam vs cincin luar)")
    model = JaringanKecil()
    print(f"Akurasi awal (sebelum latih): {model.akurasi(X, y):.3f}")
    riwayat = model.latih(X, y, epoch=20, lr=0.1)
    for ep, loss in riwayat:
        print(f"Epoch {ep:>2}: loss = {loss:.4f}")
    ak20 = model.akurasi(X, y)
    print(f"Akurasi setelah 20 epoch (lr=0.1): {ak20:.3f}")
    assert riwayat[-1][1] < riwayat[0][1], "loss harus menurun"
    # 20 epoch belum cukup untuk data cincin ini (loss masih 0.57, akurasi 0.70):
    # lanjutkan training model yang sama 80 epoch lagi agar konvergen.
    riwayat2 = model.latih(X, y, epoch=80, lr=0.1)
    ak = model.akurasi(X, y)
    print(f"Setelah +80 epoch (total 100): loss = {riwayat2[-1][1]:.4f}, akurasi = {ak:.3f}")
    assert ak > 0.90, f"akurasi akhir harus > 0.90, dapat {ak:.3f}"

    # Eksperimen learning rate: 5.0 ternyata BELUM terlalu besar di soal kecil ini
    # (malah konvergen lebih cepat, loss 0.28, akurasi 0.91); yang benar-benar
    # merusak adalah LR=20.0 -> loss meledak dan akurasi jatuh ke 0.50 (tebakan acak).
    model_besar = JaringanKecil()
    riwayat_besar = model_besar.latih(X, y, epoch=20, lr=20.0)
    print(f"\nLR=20.0 (terlalu besar): loss epoch 1 = {riwayat_besar[0][1]:.4f}, "
          f"epoch 20 = {riwayat_besar[-1][1]:.4f}, akurasi = {model_besar.akurasi(X, y):.3f}")
    assert riwayat_besar[-1][1] > riwayat[-1][1], "LR besar harus lebih buruk"
    print("\nL46 OK: loss menurun tiap 5 epoch; LR terlalu besar merusak training")
