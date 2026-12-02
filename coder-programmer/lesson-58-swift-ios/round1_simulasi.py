# Simulasi logika round1_model.swift (swift TIDAK terinstal di VM)
from dataclasses import dataclass
from typing import Optional
@dataclass
class Produk:
    id: int; nama: str; harga: int; diskon: Optional[float] = None
def harga_akhir(p):
    if p.diskon is None: return p.harga
    return int(p.harga * (1 - p.diskon))
assert harga_akhir(Produk(1, 'Kopi', 25000, 0.2)) == 20000
assert harga_akhir(Produk(2, 'Teh', 15000)) == 15000
print('L58R1 Kopi diskon 20% = 20000, Teh tanpa diskon = 15000')
print('L58R1 PASS')
