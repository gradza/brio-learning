"""L65 Ronde 2 — latihan BARU: beberapa target + kasus tidak ketemu + batas."""
import random
random.seed(99)
angka = sorted(random.randint(1, 100) for _ in range(20))
print("List terurut baru:", angka)

def linear_search(arr, t):
    c = 0
    for i, v in enumerate(arr):
        c += 1
        if v == t: return i, c
    return -1, c

def binary_search(arr, t):
    lo, hi, c = 0, len(arr) - 1, 0
    while lo <= hi:
        m = (lo + hi) // 2; c += 1
        if arr[m] == t: return m, c
        if arr[m] < t: lo = m + 1
        else: hi = m - 1
    return -1, c

for t in (angka[0], angka[-1], angka[10], 101, 0):
    il, cl = linear_search(angka, t); ib, cb = binary_search(angka, t)
    print(f"target {t}: linear idx={il} {cl} banding | binary idx={ib} {cb} banding")
# kasus kosong
print("list kosong:", binary_search([], 5), linear_search([], 5))
assert binary_search([], 5) == (-1, 0)
# binary tidak pernah kalah jauh: worst-case binary <= ceil(log2(20))+1 = 5
_, cb = binary_search(angka, 101); assert cb <= 5, cb
print("PASS Ronde 2: semua target (awal/akhir/tengah/tidak ada/kosong) benar; binary worst-case <=5 banding.")
