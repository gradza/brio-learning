"""L40 Review 2 — Analisis penjualan.csv (15 transaksi).
Kolom baru total_harga = jumlah * harga_satuan; filter total_harga >= 100000;
5 transaksi terbesar; total penjualan + rata-rata total_harga per kategori;
simpan ringkasan_penjualan.csv.
"""
import pandas as pd

df = pd.read_csv("penjualan.csv")
df["total_harga"] = df["jumlah"] * df["harga_satuan"]
print("Total baris:", len(df))
print(df[["tanggal", "produk", "kategori", "jumlah", "harga_satuan", "total_harga"]].to_string(index=False))

besar = df[df["total_harga"] >= 100000]
print(f"\nTransaksi >= Rp100.000: {len(besar)} baris")
top5 = df.sort_values("total_harga", ascending=False, kind="stable").head(5)
print("\nTop 5 transaksi terbesar:")
print(top5[["tanggal", "produk", "total_harga"]].to_string(index=False))

total_penjualan = df["total_harga"].sum()
rata_per_kategori = df.groupby("kategori")["total_harga"].mean().round(2)
print(f"\nTotal penjualan: Rp{total_penjualan:,}")
print("Rata-rata total_harga per kategori:")
print(rata_per_kategori)

ringkasan = pd.DataFrame({
    "kategori": rata_per_kategori.index,
    "rata_rata_total_harga": rata_per_kategori.values,
    "jumlah_transaksi": df.groupby("kategori").size().values,
})
ringkasan.to_csv("ringkasan_penjualan.csv", index=False)
print("\nringkasan_penjualan.csv tersimpan:")
print(ringkasan.to_string(index=False))

# Verifikasi (nilai dihitung tangan dari data di atas)
assert len(df) == 15
assert total_penjualan == 1513000
assert len(besar) == 7
assert list(top5["produk"]) == ["Kopi", "Telur", "Susu", "Susu", "Roti"]
assert list(top5["total_harga"]) == [200000, 200000, 180000, 120000, 120000]
assert abs(rata_per_kategori["Minuman"] - 106428.57) < 0.01
assert rata_per_kategori["Bahan"] == 100000.0
assert rata_per_kategori["Makanan"] == 84000.0
print("\nL40 Review 2 OK")
