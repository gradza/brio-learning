import csv, random
import pandas as pd

random.seed(30)
cabang = ["Pusat", "Utara", "Selatan"]
kategori = ["Fiksi", "Sains", "Sejarah"]
rows = [{
    "tanggal_pinjam": f"2026-12-{i % 28 + 1:02d}",
    "cabang": cabang[i % 3],
    "kategori": kategori[(i // 3) % 3],
    "lama_pinjam_hari": random.randint(5, 30),
    "status_kembali": "Belum" if i % 2 == 0 else "Sudah",
} for i in range(18)]
with open("peminjaman_buku.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)

df = pd.read_csv("peminjaman_buku.csv")
print(df.head()); df.info(); print(df.describe())
df["terlambat"] = df["lama_pinjam_hari"] > 14
masalah = df[(df["terlambat"]) & (df["status_kembali"] == "Belum")]
ringkas = masalah.groupby(["cabang", "kategori"]).agg(
    jumlah_kasus=("lama_pinjam_hari", "size"),
    rata_rata_lama=("lama_pinjam_hari", "mean")).sort_values("jumlah_kasus", ascending=False)
print(ringkas)
assert len(df) == 18 and ringkas["jumlah_kasus"].sum() == len(masalah)
teratas = ringkas.index[0]
print(f"Kesimpulan: kombinasi paling bermasalah {teratas} dengan "
      f"{ringkas.iloc[0]['jumlah_kasus']} kasus belum kembali dan rata-rata "
      f"{ringkas.iloc[0]['rata_rata_lama']:.1f} hari; cabang {teratas[0]} perlu "
      f"diprioritaskan pengingat pengembaliannya.")
# Kuis
kuis = pd.DataFrame({"kelas": ["A", "A", "B", "B"], "nilai": [60, 80, 90, 70]})
hasil = kuis[kuis["nilai"] >= 75].groupby("kelas")["nilai"].mean()
assert hasil["A"] == 80 and hasil["B"] == 90
print("552 r3 PASS")
