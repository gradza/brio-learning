# L40 Review 2 — Analisis penjualan.csv (15 transaksi).
# total_harga = jumlah x harga_satuan; 7 transaksi >= Rp100.000;
# top 5: Kopi 200rb, Telur 200rb, Susu 180rb, Susu 120rb, Roti 120rb;
# total penjualan Rp1.513.000; rata-rata per kategori: Minuman 106.428,57,
# Bahan 100.000, Makanan 84.000. Ringkasan tersimpan di ringkasan_penjualan.csv.
# Kuis Review 2: total per kategori = df.groupby('kategori')['total_harga'].sum()
# (jawaban benar).

# L40 Review 3 — Analisis penjualan.csv (data baru, 15 transaksi).
# total_harga = jumlah x harga_satuan; 3 baris pertama + .info(); filter
# Elektronik total_harga > Rp500.000 (7 baris); groupby kategori: total
# pendapatan + rata-rata jumlah + jumlah transaksi, urut total terbesar:
# Elektronik Rp21.400.000 (7), Minuman Rp390.000 (4), Bahan Rp220.000 (3),
# Makanan Rp96.000 (1). Produk tertinggi: Laptop Rp8.500.000. Tersimpan:
# ringkasan_kategori.csv + elektronik_mahal.csv.
# Kuis Review 3: df.groupby('kelas')['nilai'].mean() = Series berisi rata-rata
# nilai untuk setiap kelas (jawaban benar).
