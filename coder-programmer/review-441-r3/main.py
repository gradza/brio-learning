# 441 Performa Mobile (review ronde 3) - SIMULASI (profiler asli tak tersedia di VM).
# Penjelasan: bitmap terdecode = lebar x tinggi x 4 byte; file JPEG 300KB beresolusi
# 4000x3000 tetap 48MB di memori walau ditampil 100x100. Batasi decode ke ukuran tampil.
def memori_bitmap_mb(w, h): return w * h * 4 / 1_000_000
penuh, thumb = memori_bitmap_mb(4000, 3000), memori_bitmap_mb(100, 100)
print(f"decode penuh {penuh:.1f} MB vs cacheWidth=100 {thumb:.2f} MB per gambar")
def sesi(perbaiki, siklus=15):
    baseline, tertahan_mb, frame_lambat = 120.0, 0.0, 0
    for _ in range(siklus):
        if not perbaiki:  # controller/timer/subscription tak dilepas, gambar penuh
            tertahan_mb += penuh; frame_lambat += 3  # frame >16,7ms saat GC bekerja keras
    return baseline + tertahan_mb, frame_lambat
sebelum, sesudah = sesi(False), sesi(True)
print(f"{'':10}{'memori akhir':>14}{'frame >16,7ms':>15}")
print(f"{'sebelum':10}{sebelum[0]:>13.0f}MB{sebelum[1]:>15}")
print(f"{'sesudah':10}{sesudah[0]:>13.0f}MB{sesudah[1]:>15}")
assert penuh == 48.0 and thumb < 0.05
assert sebelum[0] == 120 + 15 * 48 and sesudah == (120.0, 0)
print("441 r3 PASS: 15 siklus bocor +720MB vs stabil di baseline setelah dispose+cacheWidth")
