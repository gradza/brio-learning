"""Kontrak publik entity cart: isi keranjang + hitung total/diskon.

Konsep bersama yang dulu membuat checkout<->keranjang circular kini tinggal
di sini; fitur keranjang dan checkout sama-sama mengimpor kontrak ini,
tidak saling mengimpor.
"""
from dataclasses import dataclass, field


@dataclass
class Cart:
    items: list[tuple[str, int]] = field(default_factory=list)  # (nama, harga)

    def tambah(self, nama: str, harga: int) -> None:
        self.items.append((nama, harga))

    def subtotal(self) -> int:
        return sum(harga for _, harga in self.items)

    def total(self, persen_diskon: int = 0) -> int:
        return self.subtotal() * (100 - persen_diskon) // 100
