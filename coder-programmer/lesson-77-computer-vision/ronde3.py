"""L77 Ronde 3 — latihan BARU: histogram kecerahan + rotasi 90 derajat + flip."""
from PIL import Image
import numpy as np
img = Image.open('L77-computer-vision/foto-grayscale.png')
g = np.array(img)
hist, _ = np.histogram(g, bins=4, range=(0, 256))
print(f"Histogram (4 bak 0-63/64-127/128-191/192-255): {hist.tolist()}")
assert hist.sum() == g.size
rot = img.rotate(90, expand=True)
print(f"Rotasi 90 derajat: {img.size} -> {rot.size}")
assert rot.size == (120, 200)
flip = img.transpose(Image.FLIP_LEFT_RIGHT)
assert flip.size == img.size
# rotasi 4x90 = kembali ke asli
rot4 = img.rotate(90, expand=True).rotate(90, expand=True).rotate(90, expand=True).rotate(90, expand=True)
assert rot4.size == img.size and np.array_equal(np.array(rot4), g)
print("Rotasi 4x90 derajat kembali ke gambar asli (piksel identik).")
rot.save('L77-computer-vision/foto-rotasi90.png')
print("PASS Ronde 3: histogram + rotasi + flip terverifikasi.")
