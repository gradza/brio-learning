# 440 - KeranjangBelanja (modul yang diuji test_keranjang.py & main.py)

class KeranjangBelanja:
    def __init__(self):
        self._item = {}  # nama -> (harga_satuan, jumlah)

    def tambah(self, nama, harga, jumlah=1):
        if harga <= 0:
            raise ValueError("harga harus > 0")
        if jumlah <= 0:
            raise ValueError("jumlah harus > 0")
        if nama in self._item:
            harga_lama, jumlah_lama = self._item[nama]
            self._item[nama] = (harga_lama, jumlah_lama + jumlah)
        else:
            self._item[nama] = (harga, jumlah)

    def hapus(self, nama):
        del self._item[nama]  # KeyError bila nama tidak ada

    def total(self):
        return sum(harga * jumlah for harga, jumlah in self._item.values())

    def total_setelah_diskon(self):
        total = self.total()
        if total >= 500_000:
            diskon = 0.20
        elif total >= 100_000:
            diskon = 0.10
        else:
            diskon = 0.0
        return total * (1 - diskon)
