"""Tangga 1/2 langkah: naif vs memoization, hitung panggilan + waktu."""
import time
hitung = {"naif": 0, "memo": 0}

def cara_naif(n):
    hitung["naif"] += 1
    if n < 0: raise ValueError("n negatif")
    return 1 if n <= 1 else cara_naif(n-1) + cara_naif(n-2)

def cara_memo(n, cache=None):
    hitung["memo"] += 1
    if n < 0: raise ValueError("n negatif")
    if cache is None: cache = {}
    if n in cache: return cache[n]
    hasil = 1 if n <= 1 else cara_memo(n-1, cache) + cara_memo(n-2, cache)
    cache[n] = hasil
    return hasil

for n in (0, 1, 2, 5, 10):
    assert cara_naif(n) == cara_memo(n)
assert cara_memo(5) == 8
for n in (20, 30, 35):
    hitung.update(naif=0, memo=0)
    t0 = time.perf_counter(); a = cara_naif(n); t_naif = time.perf_counter()-t0; c_naif = hitung["naif"]
    hitung["memo"] = 0
    t0 = time.perf_counter(); b = cara_memo(n); t_memo = time.perf_counter()-t0; c_memo = hitung["memo"]
    print(f"n={n} hasil={a} naif {t_naif:.3f}s/{c_naif} panggilan | memo {t_memo:.4f}s/{c_memo} panggilan")
    assert a == b and c_memo < c_naif / 100
print("prediksi n=50 naif: panggilan ~2x lipat tiap +1 n (eksponensial) -> menit/jam; tidak dijalankan")
print("memo n=50:", cara_memo(50), "| n=100:", cara_memo(100))
print("130-r2 OK hasil sama, panggilan memo jauh lebih sedikit, n=100 seketika")
