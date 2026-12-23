"""NumPy: suhu 7 hari x 3 kota, tanpa loop Python untuk agregat."""
import numpy as np
# baris = kota, kolom = hari
suhu = np.array([
    [31, 32, 33, 30, 29, 32, 34],   # Jakarta
    [28, 29, 30, 31, 30, 29, 28],   # Bandung
    [33, 34, 35, 34, 33, 32, 33],   # Surabaya
], dtype=float)
print("shape", suhu.shape, "dtype", suhu.dtype)
rata_kota = suhu.mean(axis=1)   # per baris
rata_hari = suhu.mean(axis=0)   # per kolom
print("rata-rata tiap kota:", np.round(rata_kota, 2))
print("rata-rata tiap hari:", np.round(rata_hari, 2))
print("tertinggi:", suhu.max(), "| sel >32:", int((suhu > 32).sum()),
      "| hari (kolom) ada >32:", int((suhu > 32).any(axis=0).sum()))
# Broadcasting: selisih tiap sel dari rata-rata kotanya
selisih = suhu - rata_kota[:, None]
assert selisih.shape == suhu.shape
assert np.allclose(selisih.mean(axis=1), 0, atol=1e-9)
assert suhu.max() == 35 and int((suhu > 32).sum()) == 8
print("439 OK axis=1 per kota, axis=0 per hari, broadcasting selisih terverifikasi")
