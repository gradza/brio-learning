import csv, random
import pandas as pd

random.seed(29)
kategori = ["Fiksi", "Sains", "Sejarah", "Teknologi"]
rows = []
for i in range(32):
    rows.append({
        "tanggal_pinjam": f"2026-12-{i % 28 + 1:02d}",
        "nama_peminjam": f"Peminjam{i + 1:02d}",
        "kategori": kategori[i % 4],
        "durasi_hari": "" if i in (3, 11, 20) else random.randint(3, 21),
        "status": "Terlambat" if i % 3 == 0 else "Tepat Waktu",
    })
with open("peminjaman.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)

df = pd.read_csv("peminjaman.csv")
print(df.head()); df.info()
print("kosong per kolom:\n", df.isna().sum())
assert df["durasi_hari"].isna().sum() == 3
df["durasi_hari"] = df["durasi_hari"].fillna(df["durasi_hari"].median())
assert df["durasi_hari"].isna().sum() == 0

terlambat_lama = df[(df["status"] == "Terlambat") & (df["durasi_hari"] > 10)] \
    .sort_values("durasi_hari", ascending=False)
print(terlambat_lama)

ringkas = df.groupby("kategori").agg(
    jumlah=("kategori", "size"), rata_rata=("durasi_hari", "mean"),
    maksimum=("durasi_hari", "max")).sort_values("rata_rata", ascending=False)
print(ringkas)
assert ringkas["jumlah"].sum() == 32

telat_per_kategori = df[df["status"] == "Terlambat"].groupby("kategori").size() \
    .sort_values(ascending=False)
print(telat_per_kategori)
teratas = telat_per_kategori.index[0]
print(f"Kesimpulan: kategori paling sering terlambat adalah {teratas} "
      f"({telat_per_kategori.iloc[0]} kali); rata-rata durasi terlama adalah "
      f"{ringkas.index[0]}, jadi {'kategori yang sama' if teratas == ringkas.index[0] else 'bukan kategori yang sama'}.")
print("552 r2 PASS")
