class Buku:
    def __init__(self, judul, penulis):
        self.judul, self.penulis, self._tersedia = judul, penulis, True
    @property
    def tersedia(self): return self._tersedia
    def pinjam(self):
        if not self._tersedia: return False
        self._tersedia = False; return True
    def kembalikan(self):
        if self._tersedia: return False
        self._tersedia = True; return True
    def __str__(self): return f"Buku({self.judul})"

class Anggota:
    batas = 2
    def __init__(self, nama):
        self.nama, self.pinjaman = nama, []
    def bisa_pinjam(self): return len(self.pinjaman) < self.batas
    def __str__(self): return f"Anggota({self.nama})"

class AnggotaPremium(Anggota):
    batas = 5

class Perpustakaan:
    def pinjam_buku(self, anggota, buku):
        if not anggota.bisa_pinjam() or not buku.tersedia: return False
        assert buku.pinjam(); anggota.pinjaman.append(buku); return True
    def kembalikan_buku(self, anggota, buku):
        if buku not in anggota.pinjaman: return False
        anggota.pinjaman.remove(buku); return buku.kembalikan()

p = Perpustakaan(); ani, budi = Anggota("Ani"), AnggotaPremium("Budi")
buku = [Buku(f"Judul {i}", "Penulis") for i in range(6)]
assert p.pinjam_buku(ani, buku[0]) is True            # (a)
assert p.pinjam_buku(budi, buku[0]) is False          # (b) buku sama
assert p.pinjam_buku(ani, buku[1]) is True
assert p.pinjam_buku(ani, buku[2]) is False           # (c) batas reguler 2
for i in (2, 3, 4): assert p.pinjam_buku(budi, buku[i]) is True  # (d) premium buku ke-3+
assert p.kembalikan_buku(ani, buku[0]) is True
assert p.pinjam_buku(ani, buku[0]) is True            # bisa dipinjam lagi
print("535 r2 PASS", ani, buku[0], "premium pinjaman:", len(budi.pinjaman))
