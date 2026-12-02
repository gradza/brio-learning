"""L40 — Pandas Dasar: DataFrame dan Series (Python & Data).
Latihan Space: siswa.csv 10 siswa (nama, kelas, nilai) -> baca dengan Pandas,
tampilkan 5 baris pertama, filter lulus (nilai >= 75), rata-rata nilai per kelas,
simpan hasil filter ke lulus.csv.
"""
import pandas as pd

df = pd.read_csv("siswa.csv")
print("=== 5 baris pertama ===")
print(df.head())
print("\n=== Ringkasan ===")
print(df.describe())
print("\n=== Lulus (nilai >= 75) ===")
lulus = df[df["nilai"] >= 75]
print(lulus)
print("\n=== Rata-rata nilai per kelas ===")
rata_kelas = df.groupby("kelas")["nilai"].mean()
print(rata_kelas)
lulus.to_csv("lulus.csv", index=False)

# Verifikasi
assert len(df) == 10 and list(df.columns) == ["nama", "kelas", "nilai"]
assert len(lulus) == 6, f"yang lulus harus 6, dapat {len(lulus)}"
assert abs(rata_kelas["A"] - 84.0) < 1e-9, rata_kelas["A"]
assert abs(rata_kelas["B"] - 74.33333333333333) < 1e-9, rata_kelas["B"]
cek = pd.read_csv("lulus.csv")
assert len(cek) == 6 and (cek["nilai"] >= 75).all()
print("\nL40 OK: head, filter lulus (6 siswa), rata-rata per kelas, lulus.csv tersimpan")
