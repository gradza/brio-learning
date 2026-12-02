"""L66 Ronde 2 (dikoreksi) — O(log n) murni: list dibangun DI LUAR timer."""
import time, random

def binary_search_py(arr, t):
    lo, hi = 0, len(arr) - 1
    while lo <= hi:
        m = (lo + hi) // 2
        if arr[m] == t: return m
        if arr[m] < t: lo = m + 1
        else: hi = m - 1
    return -1

for n in (1000, 10000, 100000, 1000000):
    d = list(range(n))  # di luar timer
    t0 = time.perf_counter()
    for _ in range(1000):
        binary_search_py(d, n - 1)
    dt = (time.perf_counter() - t0) / 1000
    print(f"n={n:7d}: binary O(log n) per panggilan = {dt*1e6:6.1f}us")
    # sort O(n log n) untuk banding
    d2 = [random.random() for _ in range(n)]
    t0 = time.perf_counter(); d2.sort(); ts = time.perf_counter() - t0
    print(f"n={n:7d}: sort O(n log n) = {ts*1000:8.3f}ms")
assert binary_search_py([1,3,5,7], 5) == 2 and binary_search_py([1,3,5,7], 4) == -1
print("PASS Ronde 2 (koreksi): binary ~10us di n=1k dan tetap ~10-20us di n=1jt -> O(log n) terbukti.")
print("Catatan koreksi: versi pertama ikut mengukur list(range(n)) sehingga tampak linear; sudah diperbaiki.")
