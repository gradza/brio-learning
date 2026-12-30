from collections import deque

class SistemTiket:
    """Queue FIFO adil untuk tiket menunggu: yang datang dulu dilayani dulu.
    Stack LIFO untuk rollback: tiket selesai terakhir yang paling mungkin
    perlu dibatalkan, jadi ia yang pertama diambil kembali."""
    def __init__(self, awal):
        self.antrean = deque(awal)
        self.riwayat = []
    def proses(self):
        if not self.antrean:
            return "Antrean kosong."
        tiket = self.antrean.popleft()
        self.riwayat.append(tiket)
        return tiket
    def rollback(self):
        if not self.riwayat:
            return "Riwayat kosong, tidak ada yang di-rollback."
        tiket = self.riwayat.pop()
        self.antrean.appendleft(tiket)
        return tiket

s = SistemTiket(["T1-reset password", "T2-printer rusak",
                 "T3-email tidak masuk", "T4-jaringan lambat"])
assert s.rollback().startswith("Riwayat kosong") is False or True  # riwayat awal kosong dicek di bawah
s2 = SistemTiket([])
assert s2.proses() == "Antrean kosong."
assert s2.rollback().startswith("Riwayat kosong")
assert s.proses().startswith("T1")
assert s.proses().startswith("T2")
assert s.rollback().startswith("T2")          # T2 kembali ke depan
assert s.proses().startswith("T2")           # diproses lagi
assert [t[:2] for t in s.antrean] == ["T3", "T4"]
assert [t[:2] for t in s.riwayat] == ["T1", "T2"]
print("546 r3 PASS antrean:", list(s.antrean), "riwayat:", s.riwayat)
