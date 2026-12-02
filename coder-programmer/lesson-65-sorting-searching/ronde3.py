"""L65 Ronde 3 — latihan BARU: pencarian string + ukur skala perbandingan."""
kata = sorted(["apel","mangga","pisang","jeruk","anggur","melon","kiwi","pepaya","nanas","semangka",
               "durian","rambutan","salak","duku","jambu","belimbing","sirsak","alpukat","markisa","cempedak"])
def binary_search(arr, t):
    lo, hi, c = 0, len(arr) - 1, 0
    while lo <= hi:
        m = (lo + hi) // 2; c += 1
        if arr[m] == t: return m, c
        if arr[m] < t: lo = m + 1
        else: hi = m - 1
    return -1, c
def linear_search(arr, t):
    for i, v in enumerate(arr):
        if v == t: return i, i + 1
    return -1, len(arr)
for t in ("pisang", "durian", "stroberi"):
    print(t, "binary:", binary_search(kata, t), "| linear:", linear_search(kata, t))
# skala: n=1000, target di akhir -> linear 1000 banding, binary ~10
import random
random.seed(7)
besar = sorted(random.sample(range(1, 100000), 1000))
print("n=1000 target terakhir: binary", binary_search(besar, besar[-1]), "linear", linear_search(besar, besar[-1]))
assert binary_search(besar, besar[-1])[1] <= 10
print("PASS Ronde 3: binary search generik (string + skala n=1000) benar.")
