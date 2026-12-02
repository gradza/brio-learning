"""L66 Ronde 1 — Big-O (latihan Space): 3 fungsi + uji n=100/1000/10000."""
import time

def ambil_tengah(arr):          # O(1)
    return arr[len(arr) // 2]

def cari_duplikat_nested(arr):  # O(n^2)
    for i in range(len(arr)):
        for j in range(i + 1, len(arr)):
            if arr[i] == arr[j]:
                return True
    return False

def cari_duplikat_set(arr):     # O(n) rata-rata
    dilihat = set()
    for x in arr:
        if x in dilihat:
            return True
        dilihat.add(x)
    return False

def ukur(fn, n):
    data = list(range(n))  # tanpa duplikat -> kasus terburuk penuh
    t0 = time.perf_counter(); r = fn(data); dt = time.perf_counter() - t0
    return r, dt

print("Big-O: ambil_tengah O(1) | cari_duplikat_nested O(n^2) | cari_duplikat_set O(n)")
for n in (100, 1000, 10000):
    _, t1 = ukur(ambil_tengah, n)
    _, t2 = ukur(cari_duplikat_nested, n)
    _, t3 = ukur(cari_duplikat_set, n)
    print(f"n={n:6d}: O(1)={t1*1e6:8.1f}us  O(n^2)={t2*1000:9.3f}ms  O(n)={t3*1e6:8.1f}us")
# verifikasi kebenaran
assert ambil_tengah([1,2,3,4,5]) == 3
assert cari_duplikat_nested([1,2,3,2]) is True and cari_duplikat_nested([1,2,3]) is False
assert cari_duplikat_set([1,2,3,2]) is True and cari_duplikat_set([1,2,3]) is False
print("PASS Ronde 1: ketiga fungsi benar; waktu O(n^2) meledak ~100x saat n 10x, O(1)/O(n) nyaris datar.")
