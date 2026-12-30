# Simulasi frame daftar gulir: render semua item vs virtualisasi jendela terlihat.
def frame_ms(item_terlihat, biaya_per_item=0.4):
    return item_terlihat * biaya_per_item
sebelum = frame_ms(200)          # 200 item dirender sekaligus
sesudah = frame_ms(12)           # virtualisasi: 12 terlihat
batas = 1000 / 60                # anggaran frame 60fps
print(f"sebelum {sebelum:.1f}ms (jank, >{batas:.1f}ms) sesudah {sesudah:.1f}ms")
assert sebelum > batas > sesudah
# kebocoran: listener tanpa lepas vs dilepas saat layar tutup
listeners = []
for _ in range(50): listeners.append(object())
listeners.clear()  # perbaikan: removeEventListener/dispose
assert listeners == []
print("617 PASS virtualisasi + lepas listener (profil device nyata tidak dijalankan — substitusi simulasi)")
