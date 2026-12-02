import re, numpy as np
from collections import Counter
def tokenisasi(teks): return re.findall(r"[a-z]+", teks.lower())
dokumen = ["Saya suka belajar coding", "Coding itu menyenangkan", "Saya suka kopi dan coding"]
vocab = sorted({t for d in dokumen for t in tokenisasi(d)})
def bow(d):
    c = Counter(tokenisasi(d)); return np.array([c.get(w, 0) for w in vocab], dtype=float)
matriks = np.stack([bow(d) for d in dokumen])
assert matriks.shape == (3, len(vocab))
assert bow("Saya suka coding")[vocab.index('saya')] == 1
print('L62R1 vocab =', vocab)
print('L62R1 matriks BoW:\n', matriks)
print('L62R1 PASS')
