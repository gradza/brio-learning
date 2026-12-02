# Simulasi logika round1_counter.kt (kotlinc TIDAK terinstal di VM)
class CounterViewModel:
    def __init__(self): self._hitung = 0
    @property
    def hitung(self): return self._hitung
    def tambah(self): self._hitung += 1
    def kurang(self):
        if self._hitung > 0: self._hitung -= 1
    def reset(self): self._hitung = 0
vm = CounterViewModel(); vm.tambah(); vm.tambah(); vm.kurang()
assert vm.hitung == 1
vm.kurang(); vm.kurang(); assert vm.hitung == 0  # tidak negatif
katalog = [{'id':1,'nama':'Kopi','harga':25000},{'id':2,'nama':'Teh','harga':15000}]
assert sum(p['harga'] for p in katalog) == 40000
print('L57R1 hitung=1 lalu 0 (floor), total katalog=40000')
print('L57R1 PASS')
