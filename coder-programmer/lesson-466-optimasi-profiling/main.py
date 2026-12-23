"""466 Optimasi profiling: duplikat nested-loop O(n^2) vs set O(n)."""
import random, timeit

random.seed(19)
data = [random.randint(0, 4000) for _ in range(5000)]

def duplikat_lambat(daftar):
    hasil = []
    for i in range(len(daftar)):
        for j in range(i + 1, len(daftar)):
            if daftar[i] == daftar[j] and daftar[i] not in hasil:
                hasil.append(daftar[i])
    return sorted(hasil)

def duplikat_cepat(daftar):
    terlihat, dup = set(), set()
    for x in daftar:
        if x in terlihat:
            dup.add(x)
        terlihat.add(x)
    return sorted(dup)

# Uji kebenaran di sampel kecil dulu (nested-loop 5000 = 12,5jt pasangan, tetap dijalankan 1x)
kecil = [3, 1, 3, 2, 1, 4]
assert duplikat_lambat(kecil) == duplikat_cepat(kecil) == [1, 3]
t_lambat = timeit.timeit(lambda: duplikat_lambat(data), number=1)
t_cepat = timeit.timeit(lambda: duplikat_cepat(data), number=20) / 20
hasil_lambat, hasil_cepat = duplikat_lambat(data), duplikat_cepat(data)
assert hasil_lambat == hasil_cepat, "hasil kedua cara harus sama"
assert t_cepat < t_lambat, "versi set harus lebih cepat"
print(f"n=5000 duplikat={len(hasil_cepat)} nested-loop={t_lambat:.3f}s set={t_cepat*1000:.2f}ms speedup={t_lambat/max(t_cepat,1e-9):.0f}x")
print("Kesimpulan: profil dulu, ganti O(n^2) -> O(n) dengan set; hasil identik.")
print("OK 466")
