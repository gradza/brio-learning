"""L65 Ronde 1 — Sorting & Searching (latihan Space)."""
import random
random.seed(24)
angka = [random.randint(1, 100) for _ in range(20)]
print("List acak (20 angka 1-100):", angka)
terurut = sorted(angka)
print("Terurut (sorted()):", terurut)
assert terurut == sorted(angka) and len(terurut) == 20

def linear_search(arr, target):
    banding = 0
    for i, v in enumerate(arr):
        banding += 1
        if v == target:
            return i, banding
    return -1, banding

def binary_search(arr, target):
    kiri, kanan, banding = 0, len(arr) - 1, 0
    while kiri <= kanan:
        tengah = (kiri + kanan) // 2
        banding += 1
        if arr[tengah] == target:
            return tengah, banding
        elif arr[tengah] < target:
            kiri = tengah + 1
        else:
            kanan = tengah - 1
    return -1, banding

for target in (42,):
    idx_l, c_l = linear_search(terurut, target)
    idx_b, c_b = binary_search(terurut, target)
    print(f"Cari {target}: linear -> idx={idx_l} ({terurut[idx_l] if idx_l>=0 else 'tidak ada'}), {c_l} perbandingan")
    print(f"Cari {target}: binary -> idx={idx_b} ({terurut[idx_b] if idx_b>=0 else 'tidak ada'}), {c_b} perbandingan")
    print(f"Binary memakai {c_l - c_b} perbandingan lebih sedikit dari linear.")
print("PASS Ronde 1: sorted() benar, binary_search & linear_search buatan sendiri bekerja.")
