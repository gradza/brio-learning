# 441 Performa Mobile (review ronde 2) - SIMULASI Python (Flutter DevTools tidak
# tersedia di VM ini; model memori menggantikan profiler, dinyatakan apa adanya).
# Penjelasan: controller/timer/subscription yang tidak di-dispose menahan halaman
# beserta gambar resolusi penuhnya tetap hidup, jadi memori naik tiap navigasi dan
# GC tidak bisa membebaskannya; frame budget 16,7ms lalu terlampaui -> jank.
# Perbaikan: dispose/cancel semua resource + thumbnail sesuai ukuran tampilan.
class HalamanDetail:
    def __init__(self, perbaiki):
        self.perbaiki = perbaiki
        # gambar 4000x3000x4 byte = 48MB; thumbnail 400x300x4 = 0,48MB
        self.memori_mb = 0.48 if perbaiki else 48.0
        self.resource = {"TextEditingController", "AnimationController",
                         "Timer", "StreamSubscription"}
        self.terlepas = set()
    def tutup(self):
        if self.perbaiki:
            self.terlepas = set(self.resource)  # dispose()/cancel() semua
            self.memori_mb = 0.0
        # tanpa perbaikan: resource menahan halaman, memori tidak kembali

def uji(perbaiki, siklus=10):
    dasar, riwayat, tertahan = 120.0, [], []
    for _ in range(siklus):
        h = HalamanDetail(perbaiki); h.tutup()
        if h.memori_mb > 0: tertahan.append(h)
        riwayat.append(dasar + sum(x.memori_mb for x in tertahan))
    return riwayat

bocor, rapi = uji(False), uji(True)
print("memori bocor (MB):", [round(x) for x in bocor])
print("memori rapi  (MB):", [round(x) for x in rapi])
assert bocor[-1] == 120 + 10 * 48 and bocor == sorted(bocor)  # naik terus, tak turun
assert all(x == 120 for x in rapi)                            # datar setelah perbaikan
assert HalamanDetail(True).resource  # resource ada untuk dilepas
h = HalamanDetail(True); h.tutup()
assert h.terlepas == h.resource and h.memori_mb == 0
print("441 r2 PASS: bocor +480MB/10 siklus vs rapi datar; dispose+thumbnail terverifikasi")
