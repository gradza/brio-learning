
"""488 r3: kelas Inventaris sesuai API soal."""
class Inventaris:
    def __init__(self, stok_awal):
        self._stok=dict(stok_awal)
    def tambah(self, nama, jumlah):
        if jumlah<=0: raise ValueError("jumlah harus positif")
        if nama not in self._stok: raise KeyError(nama)
        self._stok[nama]+=jumlah
        return self._stok[nama]
    def ambil(self, nama, jumlah):
        if jumlah<=0: raise ValueError("jumlah harus positif")
        if nama not in self._stok: raise KeyError(nama)
        if jumlah>self._stok[nama]: raise ValueError("stok tidak cukup")
        self._stok[nama]-=jumlah
        return self._stok[nama]
    def stok(self, nama):
        if nama not in self._stok: raise KeyError(nama)
        return self._stok[nama]
