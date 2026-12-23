"""487 r2: analisis penjualan NumPy tanpa loop perhitungan utama."""
import numpy as np
penjualan = np.array([
    [120,135,98,150,170,190,160],
    [90,105,115,100,130,145,125],
    [200,185,210,195,220,240,230],
    [75,88,92,110,105,120,98]])
target_harian = np.array([[130],[110],[210],[100]])
asli = penjualan.copy()
selisih = penjualan - target_harian          # broadcasting (4,7)-(4,1)
assert selisih.shape == (4,7)
total_toko = penjualan.sum(axis=1); rata_toko = penjualan.mean(axis=1)
rata_hari = penjualan.mean(axis=0)
toko_terbaik = int(np.argmax(total_toko)); hari_terbaik = int(np.argmax(rata_hari))
mask = penjualan >= target_harian
hari_capai = mask.sum(axis=1); persen = hari_capai / penjualan.shape[1] * 100
bonus = np.maximum(selisih, 0) * 0.02         # hanya kelebihan, 2%
total_bonus = bonus.sum(axis=1)
label = np.where(persen >= 50, "Konsisten", "Perlu Dorongan")
assert np.array_equal(penjualan, asli), "array asli berubah!"
print("selisih thd target:\n", selisih)
print("total per toko:", total_toko, "| rata-rata per toko:", np.round(rata_toko,2))
print("rata-rata per hari:", np.round(rata_hari,2))
print(f"toko total tertinggi: indeks {toko_terbaik} ({total_toko[toko_terbaik]})")
print(f"hari rata-rata tertinggi: indeks {hari_terbaik} ({rata_hari[hari_terbaik]:.2f})")
print("hari target tercapai:", hari_capai, "| persen:", np.round(persen,1))
print("total bonus per toko:", np.round(total_bonus,2))
print("label:", label)
assert total_toko.tolist() == [1023,810,1480,688] and toko_terbaik == 2
print("487 r2 OK")
