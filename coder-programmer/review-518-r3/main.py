"""518 r3 audit skalabilitas 1->8 instance: hitung pool + simulasi readiness."""
instances, pool_per, db_cap = 8, 30, 120
total = instances * pool_per
assert total == 240 and total > db_cap, total
reserve = 24  # cadangan admin/migrasi/monitoring
max_safe = (db_cap - reserve) // instances
assert max_safe == 12, max_safe
assert instances * max_safe + reserve == db_cap
# Tanpa cadangan pun 120//8=15, tetap jauh di bawah 30
assert db_cap // instances == 15

class Instance:
    def __init__(self, name): self.name, self.process_alive, self.db_ok = name, True, True
    def liveness(self): return self.process_alive          # proses hidup?
    def readiness(self): return self.process_alive and self.db_ok  # siap terima trafik?
    def health_old(self): return 200  # bug lama: selalu 200 walau DB putus

pool = [Instance(f"app-{i}") for i in range(8)]
pool[3].db_ok = False  # DB putus di satu instance
assert pool[3].health_old() == 200          # lama: tetap di rotasi -> error ke user
assert pool[3].liveness() is True           # jangan restart membabi buta
assert pool[3].readiness() is False         # keluarkan dari rotasi LB
ready = [i.name for i in pool if i.readiness()]
assert len(ready) == 7 and "app-3" not in ready
# Round-robin buta ke 1 lambat dari 4 = 25% trafik kena
assert 1/4 == 0.25
print(f"518 PASS: total koneksi 8x30={total} > kapasitas {db_cap}; pool aman/instance={max_safe} (cadangan {reserve}); readiness keluarkan app-3, ready={len(ready)}/8")
