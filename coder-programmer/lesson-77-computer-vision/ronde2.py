"""L77 Ronde 2 — latihan BARU: threshold berbeda (64/128/192) + deteksi tepi sederhana."""
from PIL import Image
import numpy as np
img = Image.open('L77-computer-vision/foto-grayscale.png')
g = np.array(img)
for t in (64, 128, 192):
    bw = (g >= t)
    print(f"Threshold {t}: piksel putih {100*bw.mean():.1f}%")
# deteksi tepi: selisih piksel dengan tetangga kanan (gradien horizontal)
tepi = np.abs(np.diff(g.astype(int), axis=1))
print(f"Tepi: gradien maks {tepi.max()}, rata-rata {tepi.mean():.2f}, piksel tepi kuat (>50): {(tepi>50).sum()}")
assert (tepi > 50).sum() > 0  # tepi kotak terang terdeteksi
# simpan peta tepi
Image.fromarray((np.clip(tepi, 0, 255)).astype(np.uint8)).save('L77-computer-vision/foto-tepi.png')
print("Peta tepi disimpan: foto-tepi.png")
print("PASS Ronde 2: pengaruh threshold + deteksi tepi gradien terukur.")
