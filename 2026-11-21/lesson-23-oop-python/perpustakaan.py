"""L23 — OOP di Python: Class, Object, dan Cara Memodelkan Dunia Nyata.
Latihan: class Buku + class Perpustakaan, diuji dengan buku-buku nyata.
"""

class Buku:
    """Satu buku: judul, penulis, jumlah halaman."""

    def __init__(self, judul, penulis, jumlah_halaman):
        self.judul = judul
        self.penulis = penulis
        self.jumlah_halaman = jumlah_halaman

    def ringkasan(self):
        return (
            f'"{self.judul}" karya {self.penulis} '
            f"— {self.jumlah_halaman} halaman."
        )


class Perpustakaan:
    """Menyimpan koleksi buku dan menyediakan pencarian."""

    def __init__(self, nama):
        self.nama = nama
        self.buku = []  # komposisi: Perpustakaan "memiliki" banyak Buku

    def tambah_buku(self, buku):
        if not isinstance(buku, Buku):
            raise TypeError("tambah_buku hanya menerima object Buku")
        self.buku.append(buku)

    def cari_berdasarkan_penulis(self, penulis):
        """Cari tanpa peduli huruf besar/kecil; kembalikan list Buku."""
        target = penulis.strip().lower()
        return [b for b in self.buku if b.penulis.lower() == target]

    def jumlah_buku(self):
        return len(self.buku)

    def daftar_ringkasan(self):
        return [b.ringkasan() for b in self.buku]


def main():
    perpus = Perpustakaan("Perpustakaan Brio")

    # Uji dengan 4 buku nyata (lebih dari syarat minimal 3).
    perpus.tambah_buku(Buku("Laskar Pelangi", "Andrea Hirata", 529))
    perpus.tambah_buku(Buku("Bumi Manusia", "Pramoedya Ananta Toer", 535))
    perpus.tambah_buku(Buku("Sang Pemimpi", "Andrea Hirata", 292))
    perpus.tambah_buku(Buku("Atomic Habits", "James Clear", 320))

    print(f"Perpustakaan: {perpus.nama}")
    print(f"Jumlah buku: {perpus.jumlah_buku()}")
    print("--- Semua buku ---")
    for ringkasan in perpus.daftar_ringkasan():
        print("-", ringkasan)

    print('--- Cari penulis "Andrea Hirata" ---')
    hasil = perpus.cari_berdasarkan_penulis("Andrea Hirata")
    for b in hasil:
        print("-", b.ringkasan())
    print(f"Ditemukan: {len(hasil)} buku")

    print('--- Cari penulis "andrea hirata" (huruf kecil) ---')
    print(f"Ditemukan: {len(perpus.cari_berdasarkan_penulis('andrea hirata'))} buku")

    print('--- Cari penulis "Tere Liye" (tidak ada) ---')
    print(f"Ditemukan: {len(perpus.cari_berdasarkan_penulis('Tere Liye'))} buku")

    # Uji validasi: tambah_buku menolak bukan-Buku (enkapsulasi sederhana).
    try:
        perpus.tambah_buku("bukan buku")
    except TypeError as e:
        print("Validasi OK — TypeError:", e)


if __name__ == "__main__":
    main()
