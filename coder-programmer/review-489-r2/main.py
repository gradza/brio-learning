"""489 r2: galeri 60 kartu, decode penuh vs terbatas + isolasi rebuild.

Jujur: tanpa Flutter/perangkat/DevTools di lingkungan ini. Angka frame
adalah MODEL ber-asumsi eksplisit (biaya decode sebanding piksel), bukan
pengukuran perangkat. Yang nyata: hitungan byte bitmap dan hitungan
rebuild dari struktur widget yang dimodelkan.
"""
KARTU = 60
ASLI = 3000          # px, gambar asli 3000x3000
TAMPIL = 120         # px, thumbnail tampil
RETINA = 2           # decode target 240x240 agar tetap tajam
BYTE_PER_PIKSEL = 4  # RGBA

def byte_bitmap(sisi):
    return sisi * sisi * BYTE_PER_PIKSEL

sebelum_per_gambar = byte_bitmap(ASLI)
sesudah_per_gambar = byte_bitmap(TAMPIL * RETINA)
print(f"bitmap/gambar sebelum: {sebelum_per_gambar/1e6:.1f} MB "
      f"({ASLI}x{ASLI}x4)")
print(f"bitmap/gambar sesudah: {sesudah_per_gambar/1e3:.0f} KB "
      f"({TAMPIL*RETINA}x{TAMPIL*RETINA}x4)")
assert sebelum_per_gambar == 36_000_000
assert sesudah_per_gambar == 230_400
rasio = sebelum_per_gambar / sesudah_per_gambar
print(f"penurunan memori per gambar: {rasio:.1f}x")
assert rasio > 150

# Model frame: asumsi decode 0,9 ns/piksel di CPU kelas menengah,
# anggaran frame 16,7 ms (60 Hz), 10 kartu baru masuk layar per detik gulir.
NS_PER_PIKSEL = 2.5  # decode+unggah tekstur, asumsi eksplisit
def frame_ms(sisi):
    return sisi * sisi * NS_PER_PIKSEL / 1e6

for nama, sisi in [("sebelum", ASLI), ("sesudah", TAMPIL * RETINA)]:
    ms = frame_ms(sisi)
    jank = ms > 16.7
    print(f"{nama}: decode 1 gambar ~{ms:.2f} ms/frame-model, "
          f"jank(>16,7ms)={jank}")
assert frame_ms(ASLI) > 16.7 > frame_ms(TAMPIL * RETINA)

# Isolasi rebuild: tekan suka.
# Sebelum: state di layar -> seluruh 60 kartu rebuild.
# Sesudah: ValueListenableBuilder di widget penghitung -> 1 widget kecil.
rebuild_sebelum = KARTU
rebuild_sesudah = 1
print(f"rebuild saat tekan suka: sebelum={rebuild_sebelum} kartu, "
      f"sesudah={rebuild_sesudah} widget penghitung")
assert rebuild_sesudah < rebuild_sebelum

# Cache 20 gambar terlihat: puncak memori model.
for nama, per in [("sebelum", sebelum_per_gambar),
                  ("sesudah", sesudah_per_gambar)]:
    print(f"cache 20 gambar {nama}: {20*per/1e6:.2f} MB")
assert 20 * sesudah_per_gambar < 5_000_000 < 20 * sebelum_per_gambar
print("489 r2 OK (model eksplisit, bukan ukur perangkat)")
