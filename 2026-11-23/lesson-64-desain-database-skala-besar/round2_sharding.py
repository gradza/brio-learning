import hashlib
N_SHARD = 4
def shard(user_id): return int(hashlib.md5(str(user_id).encode()).hexdigest(), 16) % N_SHARD
shards = {i: [] for i in range(N_SHARD)}
for uid in range(1000):
    shards[shard(uid)].append(uid)
beban = [len(v) for v in shards.values()]
assert sum(beban) == 1000 and max(beban) - min(beban) < 60  # sebaran cukup merata
# Routing: cari user 42 -> hanya 1 shard yang dicek
print('L64R2 sebaran 1000 user di 4 shard:', beban, f'(min {min(beban)}, max {max(beban)})')
print('L64R2 user 42 -> shard', shard(42), '| user 999 -> shard', shard(999))
# Rebalancing: tambah shard ke-5 -> sebagian key pindah (hash konsisten sederhana: hitung yang pindah)
pindah = sum(1 for uid in range(1000) if int(hashlib.md5(str(uid).encode()).hexdigest(), 16) % 5 != shard(uid))
print(f'L64R2 tambah shard ke-5: {pindah}/1000 key pindah ({pindah/10:.1f}%) — tanpa consistent hashing hampir semua pindah')
print('L64R2 PASS')
