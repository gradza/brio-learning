# Mirror: data class -> dataclass, Int? -> Optional[int], when -> if/elif, ?: -> fallback
from dataclasses import dataclass
from typing import Optional
@dataclass
class Produk: nama: str; harga: int; stok: Optional[int]
def status_stok(p: Produk) -> str:
    if p.stok is None: return "Tidak diketahui"
    if p.stok == 0: return "Habis"
    if p.stok <= 5: return "Menipis"
    return "Tersedia"
hasil=[status_stok(p) for p in [Produk("Kopi",18000,10),Produk("Teh",12000,0),Produk("Gula",15000,None)]]
assert hasil==["Tersedia","Habis","Tidak diketahui"], hasil
print("569 PASS mirror Kotlin:", hasil)
