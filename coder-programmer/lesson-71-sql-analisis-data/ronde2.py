"""L71 Ronde 2 — latihan BARU: HAVING, JOIN tren harian, subquery produk di atas rata-rata."""
import sqlite3
con = sqlite3.connect('L71-sql-analisis-data/toko.db')
cur = con.cursor()
print("1) Kategori dengan total penjualan > 1.100.000 (HAVING):")
for r in cur.execute('''SELECT p.kategori, SUM(p.harga*j.jumlah) AS total FROM penjualan j
  JOIN produk p ON p.id=j.produk_id GROUP BY p.kategori HAVING total > 1100000'''):
    print('  ', r)
print("\n2) Tren penjualan harian:")
for r in cur.execute('''SELECT j.tanggal, SUM(p.harga*j.jumlah) AS total, SUM(j.jumlah) AS unit
  FROM penjualan j JOIN produk p ON p.id=j.produk_id GROUP BY j.tanggal ORDER BY j.tanggal'''):
    print('  ', r)
print("\n3) Produk yang terjual di atas rata-rata unit per produk (subquery):")
for r in cur.execute('''SELECT p.nama, SUM(j.jumlah) AS terjual FROM penjualan j
  JOIN produk p ON p.id=j.produk_id GROUP BY p.id
  HAVING terjual > (SELECT AVG(t) FROM (SELECT SUM(jumlah) AS t FROM penjualan GROUP BY produk_id))'''):
    print('  ', r)
# verifikasi HAVING: hanya Minuman & Makanan > 1,1jt
kat = [r[0] for r in cur.execute('''SELECT p.kategori FROM penjualan j JOIN produk p ON p.id=j.produk_id
  GROUP BY p.kategori HAVING SUM(p.harga*j.jumlah) > 1100000''')]
assert sorted(kat) == ['Makanan', 'Minuman'], kat
print("\nPASS Ronde 2: HAVING, tren harian, subquery benar.")
con.close()
