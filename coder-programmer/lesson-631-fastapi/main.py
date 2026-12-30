# Validasi model ala Pydantic disimulasikan stdlib (FastAPI tidak dipasang di sesi ini)
from dataclasses import dataclass
@dataclass
class ProdukIn:
    nama: str; harga: int
    def __post_init__(self):
        if not self.nama.strip(): raise ValueError("nama kosong")
        if self.harga<0: raise ValueError("harga negatif")
assert ProdukIn("kopi",15000).harga==15000
for buruk in (("",100),("kopi",-1)):
    try: ProdukIn(*buruk); raise AssertionError("harusnya gagal")
    except ValueError: pass
print("PASS 631 validasi model input menolak data buruk")
