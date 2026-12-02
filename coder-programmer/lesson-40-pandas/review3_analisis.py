"""L40 Review 3 — Analisis penjualan.csv (15 transaksi, data baru).
Kolom baru total_harga = jumlah * harga_satuan; tampilkan 3 baris pertama +
.info(); filter kategori Elektronik dengan total_harga > 500000; groupby kategori:
total pendapatan, rata-rata jumlah barang, jumlah transaksi; urutkan dari total
pendapatan terbesar; produk total_harga tertinggi; simpan ringkasan_kategori.csv
dan elektronik_mahal.csv.
"""
import pandas as pd

df = pd.read_csv("review3_penjualan.csv")
df["total_harga"] = df["jumlah"] * df["harga_satuan"]
print("3 baris pertama:")
print(df.head(3).to_string(index=False))
print("\n.info():")
df.info()

elektronik_mahal = df[(df["kategori"] == "Elektronik") & (df["total_harga"] > 500000)]
print(f"\nElektronik dengan total_harga > Rp500.000: {len(elektronik_mahal)} baris")
print(elektronik_mahal[["tanggal", "produk", "jumlah", "harga_satuan", "total_harga"]].to_string(index=False))

ringkasan = (df.groupby("kategori")
               .agg(total_pendapatan=("total_harga", "sum"),
                    rata_rata_jumlah=("jumlah", "mean"),
                    jumlah_transaksi=("total_harga", "count"))
               .sort_values("total_pendapatan", ascending=False))
print("\nRingkasan per kategori (urut total pendapatan terbesar):")
print(ringkasan)

tertinggi = df.loc[df["total_harga"].idxmax()]
print(f"\nProduk total_harga tertinggi: {tertinggi['produk']} — Rp{tertinggi['total_harga']:,}")

ringkasan.to_csv("ringkasan_kategori.csv")
elektronik_mahal.to_csv("elektronik_mahal.csv", index=False)
print("\nTersimpan: ringkasan_kategori.csv + elektronik_mahal.csv")

# Verifikasi (nilai dihitung tangan dari data di atas)
assert len(df) == 15
assert len(elektronik_mahal) == 7
assert ringkasan.loc["Elektronik", "total_pendapatan"] == 21400000
assert ringkasan.loc["Elektronik", "jumlah_transaksi"] == 7
assert abs(ringkasan.loc["Elektronik", "rata_rata_jumlah"] - 15 / 7) < 1e-9
assert ringkasan.loc["Minuman", "total_pendapatan"] == 390000
assert ringkasan.loc["Bahan", "total_pendapatan"] == 220000
assert ringkasan.loc["Makanan", "total_pendapatan"] == 96000
assert list(ringkasan.index) == ["Elektronik", "Minuman", "Bahan", "Makanan"]
assert tertinggi["produk"] == "Laptop" and tertinggi["total_harga"] == 8500000
print("\nL40 Review 3 OK")
