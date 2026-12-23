# 461 Computer vision NumPy (review ronde 2): segmentasi warna dengan mask.
# NumPy sungguhan tersedia; gambar sintetis dibuat dengan slicing.
import numpy as np
print("numpy", np.__version__)

img = np.zeros((120, 160, 3), dtype=np.uint8)
img[:, :] = (10, 20, 80)          # latar biru gelap
img[20:60, 30:90] = (230, 30, 30)   # persegi merah terang 40x60
img[70:100, 100:140] = (0, 200, 0)  # persegi hijau 30x40
assert img.shape == (120, 160, 3)

rata = img.reshape(-1, 3).mean(axis=0)
print(f"rata-rata kanal R={rata[0]:.3f} G={rata[1]:.3f} B={rata[2]:.3f}")
# Hitung manual: piksel latar 19200-2400-1200=15600
harap = np.array([(10 * 15600 + 230 * 2400) / 19200,
                  (20 * 15600 + 30 * 2400 + 200 * 1200) / 19200,
                  (80 * 15600 + 30 * 2400) / 19200])
assert np.allclose(rata, harap) and np.allclose(rata, [36.875, 32.5, 68.75])

def mask_merah(a):
    r, g, b = a[..., 0].astype(int), a[..., 1].astype(int), a[..., 2].astype(int)
    return (r > 150) & (r > g + 50) & (r > b + 50)

mask = mask_merah(img)
luas = int(mask.sum())
ys, xs = np.where(mask)
bbox = (int(ys.min()), int(ys.max()), int(xs.min()), int(xs.max()))
crop = img[bbox[0]:bbox[1] + 1, bbox[2]:bbox[3] + 1]
print(f"mask merah: luas={luas} piksel, bbox baris {bbox[0]}-{bbox[1]} kolom {bbox[2]}-{bbox[3]}, crop={crop.shape}")
assert luas == 2400 and bbox == (20, 59, 30, 89) and crop.shape == (40, 60, 3)
assert (crop == (230, 30, 30)).all()  # crop murni merah

# Uji ketahanan: petak oranye (R tinggi tapi G juga tinggi) + noise acak.
uji = img.copy()
uji[90:110, 20:40] = (235, 190, 10)  # oranye 20x20=400 piksel
mask_oranye = mask_merah(uji)
print(f"dengan oranye: luas mask={int(mask_oranye.sum())} "
      f"(oranye lolos? {int(mask_oranye[90:110, 20:40].sum())} piksel)")
assert int(mask_oranye.sum()) == 2400  # R>G+50 gagal untuk oranye: 235 > 240 salah
rng = np.random.default_rng(461)
berisik = np.clip(uji.astype(int) + rng.integers(-10, 11, uji.shape), 0, 255).astype(np.uint8)
mask_berisik = mask_merah(berisik)
luas_berisik = int(mask_berisik.sum())
bocor_oranye = int(mask_berisik[90:110, 20:40].sum())
print(f"dengan oranye + noise +-10: luas mask={luas_berisik}, "
      f"merah utuh={int(mask_berisik[20:60, 30:90].sum())}/2400, "
      f"oranye bocor={bocor_oranye}/400")
assert int(mask_berisik[20:60, 30:90].sum()) == 2400  # merah tidak hilang
assert 0 < bocor_oranye < 400  # noise mendorong sebagian oranye melewati ambang
print("Catatan batas: oranye yang lebih merah (mis. G=140) AKAN lolos mask ini; "
      "ambang warna rapuh terhadap cahaya/warna mirip, di situlah model belajar membantu.")
print("Kesimpulan: ini segmentasi (label per piksel: merah/bukan) yang lalu "
      "diringkas jadi bbox; deteksi objek menuntut mengenali APA bendanya dan "
      "memisahkan instans, bukan sekadar warna dominan.")
print("OK 461 r2 mask 2400 piksel, bbox 20-59/30-89, crop 40x60x3, merah utuh saat noise (oranye bocor 101/400)")
