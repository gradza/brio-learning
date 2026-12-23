# 461 Detektif warna NumPy (review ronde 3): klasifikasi vs deteksi vs segmentasi.
import math
from pathlib import Path
import numpy as np

print("numpy", np.__version__)
rng = np.random.default_rng(461)
H, W = 140, 180
# Latar gradien kebiruan-hijau; objek merah dominan berlapis kekuatan warna.
yy, xx = np.mgrid[0:H, 0:W]
img = np.zeros((H, W, 3), dtype=np.int16)
img[..., 0] = 60 + xx // 6
img[..., 1] = 105 + yy // 7
img[..., 2] = 140 - xx // 9
cy, cx = 72, 96
r = np.sqrt((yy - cy) ** 2 + (xx - cx) ** 2)
img[r <= 46] = [165, 130, 90]    # cincin luar: merah lemah
img[r <= 40] = [185, 95, 70]     # cincin tengah: merah sedang
img[r <= 34] = [240, 30, 25]     # inti: merah kuat
img[8:20, 8:20] = [160, 125, 60] # bercak oranye jauh: calon false positive ambang longgar
img = np.clip(img + rng.integers(-4, 5, img.shape), 0, 255).astype(np.uint8)
assert img.shape == (140, 180, 3) and img.shape[0] >= 120 and img.shape[1] >= 160

x = img.astype(np.float32) / 255.0  # normalisasi 0-1
assert x.min() >= 0.0 and x.max() <= 1.0
for i, nama in enumerate("RGB"):
    print(f"kanal {nama}: rata-rata={x[..., i].mean():.4f} maks={x[..., i].max():.4f}")

def ringkas_mask(mask):
    ys, xs = np.nonzero(mask)
    bbox = (int(ys.min()), int(ys.max()) + 1, int(xs.min()), int(xs.max()) + 1)  # y0,y1,x0,x1 eksklusif akhir
    luas = int(mask.sum())
    return bbox, luas, 100.0 * luas / mask.size

def buat_mask(ambang_r, selisih):
    R, G, B = x[..., 0], x[..., 1], x[..., 2]
    return (R > ambang_r) & (R > G + selisih) & (R > B + selisih)

mask = buat_mask(0.6, 0.2)
bbox, luas, persen = ringkas_mask(mask)
print(f"mask dasar R>0,6 & R>G+0,2 & R>B+0,2: bbox(y0,y1,x0,x1)={bbox} luas={luas} px ({persen:.2f}% area)")
teori = math.pi * 40 ** 2
assert abs(luas - teori) / teori < 0.05, (luas, teori)  # lingkaran r=40 yang tertangkap mask dasar
assert bbox == (cy - 40, cy + 41, cx - 40, cx + 41), bbox

# Tiga versi turunan; bentuk tensor dicatat.
hanya_r = np.zeros_like(x); hanya_r[..., 0] = x[..., 0]
tukar_rb = x[:, :, [2, 1, 0]]                       # R<->B: urutan kanal berubah total
crop = x[bbox[0]:bbox[1], bbox[2]:bbox[3]]          # crop tepat bbox objek
for nama, t in [("asli", x), ("hanya-R", hanya_r), ("R<->B", tukar_rb), ("crop objek", crop)]:
    print(f"versi {nama}: bentuk tensor {t.shape}")
assert hanya_r[..., 1].max() == 0 and hanya_r[..., 2].max() == 0
assert np.allclose(tukar_rb[..., 0], x[..., 2]) and np.allclose(tukar_rb[..., 2], x[..., 0])
assert crop.shape == (bbox[1] - bbox[0], bbox[3] - bbox[2], 3)
# Bukti urutan kanal menentukan hasil: mask yang sama di tensor tertukar menangkap hampir nol.
mask_tukar = (tukar_rb[..., 0] > 0.6) & (tukar_rb[..., 0] > tukar_rb[..., 1] + 0.2) \
    & (tukar_rb[..., 0] > tukar_rb[..., 2] + 0.2)
print(f"mask di tensor R<->B: {int(mask_tukar.sum())} px (objek hilang bila urutan kanal salah)")
assert mask_tukar.sum() < 0.01 * luas

print(f"{'ambang':<28} {'bbox':<22} {'luas':>7} {'% area':>7}")
hasil = {}
for nama, ar, sel in [("ketat R>0,8 selisih 0,35", 0.8, 0.35),
                      ("dasar R>0,6 selisih 0,2", 0.6, 0.2),
                      ("longgar R>0,55 selisih 0,1", 0.55, 0.1)]:
    b, l, p = ringkas_mask(buat_mask(ar, sel))
    hasil[nama] = (b, l)
    print(f"{nama:<28} {str(b):<22} {l:>7} {p:>6.2f}%")
ketat, longgar = hasil["ketat R>0,8 selisih 0,35"], hasil["longgar R>0,55 selisih 0,1"]
assert ketat[1] < luas < longgar[1]
assert ketat[0][0] > bbox[0] and ketat[0][2] > bbox[2]      # ketat: bbox menyusut ke inti
assert longgar[0][0] <= 8 and longgar[0][2] <= 8            # longgar: bercak oranye ikut tertangkap
assert longgar[0][1] >= bbox[1] and longgar[0][3] >= bbox[3]

artefak = Path(__file__).resolve().parent / "deteksi.npz"
np.savez_compressed(artefak, asli=x, hanya_r=hanya_r, tukar_rb=tukar_rb, crop=crop, mask=mask)
assert artefak.stat().st_size > 0
print("artefak:", artefak.name, artefak.stat().st_size, "byte")
print("""Kesimpulan: klasifikasi memberi satu label untuk seluruh gambar ("ada objek
merah"), deteksi memberi lokasi kasar berupa bbox, segmentasi memberi mask
per-piksel yang mengikuti bentuk objek. Urutan kanal (RGB vs BGR) menentukan
kanal mana yang dibandingkan, jadi salah urutan membuat objek hilang.
Ambang ketat mengecilkan bbox ke inti dan berisiko memotong objek; ambang
longgar menangkap cincin lemah tetapi juga false positive. Ambang dipilih
dari distribusi warna objek vs latar, bukan ditebak.""")
print(f"OK 461 r3 bbox={bbox} luas={luas}px ({persen:.2f}%) ketat={ketat[1]}px longgar={longgar[1]}px crop={crop.shape}")
