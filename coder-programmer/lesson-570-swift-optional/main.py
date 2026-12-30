# Mirror: struct (value type, copy) -> dataclass + copy; Optional -> Optional; guard let -> early return
import copy
from dataclasses import dataclass
from typing import Optional
@dataclass
class Produk: nama: str; harga: int
def ringkasan(p: Optional[Produk]) -> str:
    if p is None: return "Tidak ada produk"   # guard let ... else { return }
    return f"{p.nama}: Rp{p.harga}"
a=Produk("Kopi",18000); b=copy.copy(a); b.harga=1
assert ringkasan(a)=="Kopi: Rp18000" and ringkasan(None)=="Tidak ada produk" and a.harga==18000
print("570 PASS mirror Swift guard-let + struct value-copy")
