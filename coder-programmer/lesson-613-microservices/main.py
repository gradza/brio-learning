# Monolith modular toko: batas katalog/pesanan/pembayaran sebagai modul, bukan layanan terpisah.
class Katalog:
    def __init__(self): self.barang = {"kopi": 15000}
    def harga(self, sku): return self.barang[sku]
class Pesanan:
    def __init__(self, katalog): self.katalog, self.items = katalog, []
    def tambah(self, sku): self.items.append(sku)
    def total(self): return sum(self.katalog.harga(s) for s in self.items)
class Pembayaran:
    def bayar(self, total): return {"status": "lunas", "total": total}
k = Katalog(); p = Pesanan(k); p.tambah("kopi")
assert Pembayaran().bayar(p.total()) == {"status": "lunas", "total": 15000}
print("613 PASS monolith modular jalan; pisah layanan hanya bila tim/skala/deploy independen terbukti perlu")
