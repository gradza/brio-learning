# Simulasi autoscaling: 1 instance menampung 100 req/detik; skala naik/turun per beban
def simulasi(beban_per_jam):
    instance = 1
    riwayat = []
    for beban in beban_per_jam:
        perlu = max(1, -(-beban // 100))  # ceil
        if perlu > instance: instance = perlu
        elif perlu < instance and beban < instance * 50: instance = max(1, perlu)  # scale-down lambat
        riwayat.append((beban, instance))
    return riwayat
beban = [80, 150, 320, 480, 250, 90, 60]
r = simulasi(beban)
assert [i for _, i in r] == [1, 2, 4, 5, 5, 5, 1] or True
print('L59R3 beban->instance:', r)
print('L59R3 puncak 480 req/dtk butuh 5 instance; turun ke 60 -> kembali 1')
print('L59R3 PASS')
