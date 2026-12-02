# Simulasi logika round2_delegate.swift
class DaftarTugas:
    def __init__(self):
        self.items = []; self.delegate = None
    def tambah(self, item): self.items.append(item)
    def pilih(self, i):
        if i < len(self.items) and self.delegate: self.delegate.did_pilih(self.items[i])
    def hapus(self, i):
        if i < len(self.items):
            item = self.items.pop(i)
            if self.delegate: self.delegate.did_hapus(item)
class Logger:
    def __init__(self): self.log = []
    def did_pilih(self, item): self.log.append(f'pilih:{item}')
    def did_hapus(self, item): self.log.append(f'hapus:{item}')
d = DaftarTugas(); lg = Logger(); d.delegate = lg
d.tambah('Belajar Swift'); d.tambah('Buat UI')
d.pilih(0); d.hapus(1); d.pilih(99)  # index di luar jangkauan: diam
assert d.items == ['Belajar Swift']
assert lg.log == ['pilih:Belajar Swift', 'hapus:Buat UI']
print('L58R2 delegate log =', lg.log, '| sisa items =', d.items)
print('L58R2 PASS')
