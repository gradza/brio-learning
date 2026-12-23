"""489 r3: galeri 30 thumbnail + spinner, 3 perbaikan terarah.
Jujur: tanpa perangkat/DevTools; tabel frame adalah MODEL ber-asumsi
eksplisit. Nyata: hitungan piksel fisik (DPR) dan byte bitmap.
"""
THUMB = 30
TAMPIL_CSS = 120
DPR = 3
FISIK = TAMPIL_CSS * DPR          # 360 px fisik
SUMBER = (4000, 3000)
print(f"thumbnail {TAMPIL_CSS} CSS x DPR {DPR} = {FISIK} px fisik; "
      f"decode target {FISIK}x{FISIK}, bukan {SUMBER[0]}x{SUMBER[1]}")
byte_penuh = SUMBER[0] * SUMBER[1] * 4
byte_target = FISIK * FISIK * 4
print(f"bitmap: penuh {byte_penuh/1e6:.0f} MB vs target "
      f"{byte_target/1e6:.2f} MB ({byte_penuh/byte_target:.0f}x lebih kecil)")
assert byte_penuh == 48_000_000 and byte_target == 518_400

# Model 10 detik gulir, 600 frame @60Hz, thumbnail baru 3/detik.
# Asumsi eksplisit: decode+unggah 2,5 ns/piksel; rebuild spinner seluruh
# layar 4 ms/frame vs widget kecil 0,05 ms; repaint statis 2 ms.
def simulasi(decode_px, rebuild_ms, repaint_ms):
    frame_lewat = 0; terlama = 0.0
    for f in range(600):
        ms = rebuild_ms + repaint_ms
        if f % 20 == 0:  # thumbnail baru masuk
            ms += decode_px * 2.5 / 1e6
        terlama = max(terlama, ms)
        frame_lewat += ms > 16.7
    return frame_lewat, round(terlama, 2)

sebelum = simulasi(SUMBER[0]*SUMBER[1], 4.0, 2.0)
sesudah = simulasi(FISIK*FISIK, 0.05, 0.0)
print("tabel model sebelum-sesudah (600 frame):")
print(f"  sebelum: frame>16,7ms={sebelum[0]}, terlama={sebelum[1]} ms")
print(f"  sesudah: frame>16,7ms={sesudah[0]}, terlama={sesudah[1]} ms")
assert sesudah[0] < sebelum[0] and sesudah[1] < 16.7
print("paling berdampak menurut model: batasi decode (30 ms -> 0,3 ms "
      "per thumbnail baru); isolasi spinner dan RepaintBoundary "
      "menghilangkan sisa rebuild/repaint tiap frame.")
print("489 r3 OK (model eksplisit, bukan ukur perangkat)")
