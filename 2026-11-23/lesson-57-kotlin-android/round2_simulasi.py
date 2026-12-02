# Simulasi logika round2_navigasi.kt
from dataclasses import dataclass
from typing import Union
class Beranda: pass
@dataclass
class Detail: produk_id: int
class Keranjang: pass
Layar = Union[Beranda, Detail, Keranjang]
def judul(l):
    if isinstance(l, Beranda): return "Beranda"
    if isinstance(l, Detail): return f"Detail produk #{l.produk_id}"
    return "Keranjang"
tumpukan = [Beranda(), Detail(7), Keranjang()]
assert [judul(x) for x in tumpukan] == ["Beranda", "Detail produk #7", "Keranjang"]
tumpukan.pop()
assert judul(tumpukan[-1]) == "Detail produk #7"
print('L57R2 navigasi: Beranda -> Detail #7 -> Keranjang, back -> Detail #7')
print('L57R2 PASS')
