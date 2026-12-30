import numpy as np
penjualan = np.array([[10, 12, 11, 13, 12, 14, 15],
                      [5, 6, 5, 7, 6, 8, 7],
                      [20, 18, 19, 21, 20, 22, 23]])
total_produk = penjualan.sum(axis=1); total_hari = penjualan.sum(axis=0)
harga = np.array([1000, 2000, 500])[:, None]  # broadcasting kolom
pendapatan = (penjualan * harga).sum(axis=1)
assert total_produk.tolist() == [87, 44, 143]
assert total_hari.tolist() == [35, 36, 35, 41, 38, 44, 45]
assert pendapatan.tolist() == [87000, 88000, 71500]
print("615 PASS total/produk", total_produk, "total/hari", total_hari, "pendapatan", pendapatan)
