# Simulasi logika round3_codable.swift (json decode + filter)
import json
from dataclasses import dataclass
@dataclass
class Pengguna:
    id: int; nama: str; email: str; aktif: bool
data = json.loads('[{"id": 1, "nama": "Ani", "email": "[EMAIL-REDACTED]", "aktif": true}, {"id": 2, "nama": "Budi", "email": "[EMAIL-REDACTED]", "aktif": false}]')
daftar = [Pengguna(**d) for d in data]
aktif = [p for p in daftar if p.aktif]
assert len(aktif) == 1 and aktif[0].nama == 'Ani'
print('L58R3 decode 2 pengguna, aktif =', [p.nama for p in aktif])
print('L58R3 PASS')
