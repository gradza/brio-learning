"""L66 Ronde 3 — latihan BARU: bandingkan O(n) vs O(n^2) pada tugas sama + analisis ruang."""
import time
def jumlah_pasangan_n2(arr):  # O(n^2) waktu, O(1) ruang
    total = 0
    for i in range(len(arr)):
        for j in range(len(arr)):
            total += arr[i] * arr[j]
    return total
def jumlah_pasangan_n(arr):   # O(n) waktu, O(1) ruang (rumus: (sum)^2)
    s = sum(arr)
    return s * s
for n in (50, 100, 200):
    d = list(range(1, n + 1))
    t0 = time.perf_counter(); r2 = jumlah_pasangan_n2(d); t2 = time.perf_counter() - t0
    t0 = time.perf_counter(); rn = jumlah_pasangan_n(d); tn = time.perf_counter() - t0
    assert r2 == rn, (r2, rn)
    print(f"n={n}: O(n^2)={t2*1000:.3f}ms hasil={r2} | O(n)={tn*1e6:.1f}us hasil={rn} | sama={r2==rn}")
print("PASS Ronde 3: hasil identik, O(n) jauh lebih cepat; Big-O waktu != Big-O ruang.")
