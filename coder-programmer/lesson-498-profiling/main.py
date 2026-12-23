"""498: benchmark duplikat O(n^2) vs O(n) + 3 test kebenaran."""
import pathlib, timeit
HERE = pathlib.Path(__file__).parent
def lambat(data):
    for i in range(len(data)):
        for j in range(i+1, len(data)):
            if data[i] == data[j]: return True
    return False
def cepat(data):
    terlihat = set()
    for x in data:
        if x in terlihat: return True
        terlihat.add(x)
    return False
# Tiga test kebenaran (termasuk duplikat di ujung dan daftar kosong)
assert lambat([1,2,3]) == cepat([1,2,3]) == False
assert lambat([1,2,3,1]) == cepat([1,2,3,1]) == True
assert lambat([]) == cepat([]) == False
baris = ["# 498 benchmark duplikat (data unik, kasus terburuk)", "",
         "| n | lambat (ms) | cepat (ms) | rasio |", "|---:|---:|---:|---:|"]
for n in (500, 1000, 2000):
    data = list(range(n))
    t_lambat = timeit.timeit(lambda: lambat(data), number=3) / 3 * 1000
    t_cepat = timeit.timeit(lambda: cepat(data), number=20) / 20 * 1000
    baris.append(f"| {n} | {t_lambat:.2f} | {t_cepat:.3f} | {t_lambat/t_cepat:.0f}x |")
    print(f"n={n} lambat={t_lambat:.2f}ms cepat={t_cepat:.3f}ms rasio={t_lambat/t_cepat:.0f}x")
baris += ["", "Selisih membesar karena lambat O(n^2): n naik 4x -> kerja ~16x;",
          "cepat O(n): n naik 4x -> kerja ~4x. Profiling dulu, baru optimasi."]
(HERE/"tabel-benchmark.md").write_text("\n".join(baris)+"\n")
print("498 OK")
