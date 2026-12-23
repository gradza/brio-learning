"""Greedy koin [1,3,4] vs brute force/DP untuk target 1..12."""
from functools import lru_cache

KOIN = (1, 3, 4)

def greedy(target):
    sisa, hasil = target, []
    for k in sorted(KOIN, reverse=True):
        while sisa >= k:
            hasil.append(k); sisa -= k
    return hasil

@lru_cache(maxsize=None)
def optimal(target):
    if target == 0:
        return ()
    kandidat = [optimal(target - k) + (k,) for k in KOIN if k <= target]
    return min(kandidat, key=len)

def pilih_kegiatan(kegiatan):
    hasil, selesai_terakhir = [], -1
    for mulai, selesai in sorted(kegiatan, key=lambda x: x[1]):
        if mulai >= selesai_terakhir:
            hasil.append((mulai, selesai)); selesai_terakhir = selesai
    return hasil

gagal = []
for t in range(1, 13):
    g, o = greedy(t), list(optimal(t))
    print(f"target {t:2d}: greedy {g} ({len(g)}) optimal {o} ({len(o)})")
    if len(g) > len(o):
        gagal.append(t)
print("target greedy gagal:", gagal)
assert gagal == [6, 10], gagal
assert greedy(6) == [4, 1, 1] and sorted(optimal(6)) == [3, 3]
# Greedy BENAR untuk interval scheduling (pilih selesai paling awal):
assert pilih_kegiatan([(1,4),(2,3),(3,5),(5,7),(4,6)]) == [(2,3),(3,5),(5,7)]
print("433 OK greedy gagal target 6 dan 10 (6: 4+1+1=3 koin vs 3+3=2); interval greedy optimal")
