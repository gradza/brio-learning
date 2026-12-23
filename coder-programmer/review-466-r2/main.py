"""466 r2: titik impas indeks inventaris 30rb produk, 5rb pencarian."""
import timeit, cProfile, pstats, io
produk = [{"sku": f"SKU-{i:05d}", "nama": f"Produk {i}", "stok": i % 50} for i in range(30000)]
cari = [f"SKU-{i*6:05d}" for i in range(4990)] + [f"HILANG-{i}" for i in range(10)]
def linear(daftar):
    hasil = []
    for sku in cari:
        hasil.append(next((p for p in daftar if p["sku"] == sku), None))
    return hasil
def bangun_indeks(daftar):
    return {p["sku"]: p for p in daftar}
def via_indeks(indeks):
    return [indeks.get(sku) for sku in cari]
t_linear = timeit.timeit(lambda: linear(produk), number=1)
t_bangun = timeit.timeit(lambda: bangun_indeks(produk), number=10) / 10
indeks = bangun_indeks(produk)
t_cari = timeit.timeit(lambda: via_indeks(indeks), number=10) / 10
assert linear(produk) == via_indeks(indeks)
pr = cProfile.Profile(); pr.enable(); linear(produk); pr.disable()
s = io.StringIO(); pstats.Stats(pr, stream=s).sort_stats("cumulative").print_stats(3)
print(s.getvalue().splitlines()[4] if len(s.getvalue().splitlines()) > 4 else "")
# Skenario 10 pencarian saja, biaya bangun indeks tetap dihitung
cari10 = cari[:10]
def linear10():
    return [next((p for p in produk if p["sku"] == sku), None) for sku in cari10]
t_lin10 = timeit.timeit(linear10, number=10) / 10
print(f"5000 cari: linear={t_linear:.4f}s indeks bangun={t_bangun:.4f}s cari={t_cari:.4f}s total={t_bangun+t_cari:.4f}s")
print(f"10 cari: linear={t_lin10:.4f}s vs bangun+cari~{t_bangun:.4f}s")
assert t_bangun + t_cari < t_linear  # indeks menang besar di 5000 pencarian
print("Kesimpulan: linear O(n*m), indeks O(n+m). Indeks menang bila pencarian banyak/")
print("berulang; untuk 10 pencarian sekali pakai biaya bangun bisa tak sebanding.")
print("Keputusan dari pengukuran+profiling, bukan asumsi dict selalu lebih baik.")
print("466 r2 OK")
