from collections import deque

class PusatCetak:
    """Queue untuk antrean cetak (FIFO adil: yang datang dulu dicetak dulu).
    Stack untuk riwayat selesai (LIFO: kesalahan terakhir paling mudah diambil kembali)."""
    def __init__(self):
        self.antrean = deque()   # queue: enqueue=append, dequeue=popleft
        self.selesai = []        # stack: push=append, pop=pop
    def tambah_dokumen(self, nama):
        self.antrean.append(nama)
    def cetak_berikutnya(self):
        if not self.antrean:
            return "Antrean kosong, tidak ada yang dicetak."
        dok = self.antrean.popleft()
        self.selesai.append(dok)
        return dok
    def lihat_antrean(self):
        return list(self.antrean)
    def ambil_selesai_terakhir(self):
        if not self.selesai:
            return "Riwayat kosong, belum ada dokumen selesai."
        return self.selesai.pop()

p = PusatCetak()
assert p.cetak_berikutnya().startswith("Antrean kosong")
assert p.ambil_selesai_terakhir().startswith("Riwayat kosong")
for d in "ABC":
    p.tambah_dokumen(d)
assert p.lihat_antrean() == ["A", "B", "C"]
assert p.cetak_berikutnya() == "A"
assert p.cetak_berikutnya() == "B"
assert p.ambil_selesai_terakhir() == "B"
assert p.cetak_berikutnya() == "C"
print("546 r2 PASS")
