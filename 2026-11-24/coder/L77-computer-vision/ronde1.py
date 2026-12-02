"""L77 Ronde 1 — Computer Vision (latihan Space): foto -> grayscale, perkecil 1/2, threshold 128.
CATATAN: Pillow & numpy TERSEDIA di VM ini (lebih baik dari asumsi tugas) — dipakai nyata, tanpa substitusi PPM."""
from PIL import Image
import numpy as np
# Buat "foto" sintetis 200x120: gradien + kotak terang (mewakili objek), agar deterministik
w, h = 200, 120
arr = np.zeros((h, w, 3), dtype=np.uint8)
for y in range(h):
    for x in range(w):
        arr[y, x] = [x % 256, (x + y) % 256, y % 256]
arr[40:80, 60:140] = [255, 220, 180]  # "objek" terang
img = Image.fromarray(arr, 'RGB')
img.save('L77-computer-vision/foto-asli.png')
print(f"Foto asli: ukuran {img.size} (matriks {h}x{w}x3 RGB), rata-rata kecerahan {np.mean(arr):.1f}")

gray = img.convert('L')
gray.save('L77-computer-vision/foto-grayscale.png')
g = np.array(gray)
print(f"Grayscale: ukuran {gray.size} (matriks {g.shape}), rata-rata kecerahan {g.mean():.1f}")

kecil = gray.resize((gray.width // 2, gray.height // 2))
kecil.save('L77-computer-vision/foto-kecil.png')
print(f"Diperkecil setengah: {kecil.size} (matriks {np.array(kecil).shape})")

bw = kecil.point(lambda p: 255 if p >= 128 else 0)
bw.save('L77-computer-vision/foto-hitam-putih.png')
b = np.array(bw)
print(f"Hitam-putih (threshold 128): {bw.size}, piksel putih {(b==255).sum()} / {b.size} ({100*(b==255).mean():.1f}%)")
assert gray.size == (200, 120) and kecil.size == (100, 60) and bw.size == (100, 60)
print("""
INFO YANG HILANG (3 kalimat):
1. Warna hilang total: grayscale membuang hue/saturasi sehingga objek merah dan hijau dengan kecerahan sama jadi tak terbedakan.
2. Detail halus hilang: memperkecil setengah membuang 3/4 piksel sehingga tepi dan tekstur kecil lenyap.
3. Gradasi hilang: threshold 128 mengubah 256 tingkat abu-abu menjadi hanya hitam/putih sehingga bayangan dan transisi halus musnah.
""")
print("PASS Ronde 1: grayscale + resize 1/2 + threshold 128 dengan Pillow nyata, ukuran & kecerahan terukur.")
