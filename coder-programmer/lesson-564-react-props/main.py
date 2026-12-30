# Mirror render komponen->string: props read-only (dataclass frozen), key=id stabil.
from dataclasses import FrozenInstanceError, dataclass
@dataclass(frozen=True)
class Props: nama: str; harga: int; stok: int
def kartu_produk(p: Props) -> str:
    label = "Habis" if p.stok == 0 else f"Stok {p.stok}"
    return f"<article><h3>{p.nama}</h3><p>Rp{p.harga:,}</p><p>{label}</p></article>".replace(",", ".")
produk=[(1,Props("Kopi",18000,10)),(2,Props("Teh",12000,0)),(3,Props("Gula",15000,5)),(4,Props("Susu",9000,2))]
html="<section>"+"".join(f'<!-- key={i} -->'+kartu_produk(p) for i,p in produk)+"</section>"
assert html.count("<article>")==4 and "Habis" in html and "key=2" in html
try:
    produk[0][1].stok=99; raise AssertionError("props bisa diubah!")
except FrozenInstanceError: pass
print("564 PASS 4 kartu, label Habis, key=id, props immutable:", html[:80]+"...")
