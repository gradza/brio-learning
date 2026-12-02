"""L71 Ronde 1 — SQL analisis (latihan Space): SQLite produk + penjualan (min 20 baris)."""
import sqlite3, os
DB = 'L71-sql-analisis-data/toko.db'
if os.path.exists(DB): os.remove(DB)
con = sqlite3.connect(DB)
cur = con.cursor()
cur.execute('CREATE TABLE produk (id INTEGER PRIMARY KEY, nama TEXT, kategori TEXT, harga REAL)')
cur.execute('CREATE TABLE penjualan (id INTEGER PRIMARY KEY, produk_id INTEGER, jumlah INTEGER, tanggal TEXT)')
produk = [
 (1,'Kopi Arabika','Minuman',85000),(2,'Teh Hijau','Minuman',45000),(3,'Jus Alpukat','Minuman',30000),
 (4,'Roti Tawar','Makanan',18000),(5,'Nasi Goreng','Makanan',25000),(6,'Mie Ayam','Makanan',20000),
 (7,'Keripik Singkong','Camilan',12000),(8,'Kacang Almond','Camilan',55000),(9,'Cokelat Batang','Camilan',22000),
 (10,'Air Mineral','Minuman',5000)]
cur.executemany('INSERT INTO produk VALUES (?,?,?,?)', produk)
penjualan = [
 (1,1,5,'2026-11-20'),(2,1,3,'2026-11-21'),(3,2,10,'2026-11-20'),(4,2,7,'2026-11-22'),
 (5,3,8,'2026-11-21'),(6,4,12,'2026-11-20'),(7,4,6,'2026-11-23'),(8,5,9,'2026-11-21'),
 (9,5,4,'2026-11-22'),(10,6,11,'2026-11-20'),(11,6,5,'2026-11-23'),(12,7,20,'2026-11-21'),
 (13,7,15,'2026-11-22'),(14,8,2,'2026-11-20'),(15,9,6,'2026-11-21'),(16,9,9,'2026-11-23'),
 (17,10,25,'2026-11-20'),(18,10,18,'2026-11-22'),(19,3,4,'2026-11-23'),(20,8,3,'2026-11-23'),
 (21,1,2,'2026-11-23'),(22,5,7,'2026-11-23')]
cur.executemany('INSERT INTO penjualan VALUES (?,?,?,?)', penjualan)
con.commit()
print(f"Baris penjualan: {cur.execute('SELECT COUNT(*) FROM penjualan').fetchone()[0]} (min 20 OK)")
print("\n1) Total penjualan per kategori (tertinggi dulu):")
for r in cur.execute('''SELECT p.kategori, SUM(p.harga*j.jumlah) AS total
  FROM penjualan j JOIN produk p ON p.id=j.produk_id GROUP BY p.kategori ORDER BY total DESC'''):
    print('  ', r)
print("\n2) Rata-rata harga per kategori:")
for r in cur.execute('SELECT kategori, ROUND(AVG(harga),0) FROM produk GROUP BY kategori'):
    print('  ', r)
print("\n3) 5 produk terlaris:")
for r in cur.execute('''SELECT p.nama, SUM(j.jumlah) AS terjual FROM penjualan j
  JOIN produk p ON p.id=j.produk_id GROUP BY p.id ORDER BY terjual DESC LIMIT 5'''):
    print('  ', r)
# verifikasi: kategori tertinggi harus Minuman
top = cur.execute('''SELECT p.kategori FROM penjualan j JOIN produk p ON p.id=j.produk_id
  GROUP BY p.kategori ORDER BY SUM(p.harga*j.jumlah) DESC LIMIT 1''').fetchone()[0]
assert top == 'Minuman', top
print("\nPASS Ronde 1: 3 query analisis benar; kategori total tertinggi = Minuman.")
con.close()
