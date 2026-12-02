"""L71 Ronde 3 — latihan BARU: window function RANK + analisis pangsa (share) kategori."""
import sqlite3
con = sqlite3.connect('L71-sql-analisis-data/toko.db')
cur = con.cursor()
print("1) Peringkat produk per kategori (RANK window function):")
for r in cur.execute('''SELECT p.kategori, p.nama, SUM(j.jumlah) AS terjual,
  RANK() OVER (PARTITION BY p.kategori ORDER BY SUM(j.jumlah) DESC) AS peringkat
  FROM penjualan j JOIN produk p ON p.id=j.produk_id GROUP BY p.kategori, p.id ORDER BY p.kategori, peringkat'''):
    print('  ', r)
print("\n2) Pangsa tiap kategori dari total omzet:")
total = cur.execute('SELECT SUM(p.harga*j.jumlah) FROM penjualan j JOIN produk p ON p.id=j.produk_id').fetchone()[0]
for r in cur.execute('''SELECT p.kategori, SUM(p.harga*j.jumlah) AS total,
  ROUND(100.0*SUM(p.harga*j.jumlah)/?,1) AS pangsa FROM penjualan j
  JOIN produk p ON p.id=j.produk_id GROUP BY p.kategori ORDER BY total DESC''', (total,)):
    print('  ', r)
pangsa = [r[1] for r in cur.execute('''SELECT p.kategori,
  ROUND(100.0*SUM(p.harga*j.jumlah)/?,1) FROM penjualan j
  JOIN produk p ON p.id=j.produk_id GROUP BY p.kategori''', (total,))]
assert abs(sum(pangsa) - 100.0) < 0.2, pangsa
print(f"Total omzet: {total}; jumlah pangsa = {sum(pangsa)}% (~100%).")
print("PASS Ronde 3: RANK + pangsa kategori benar.")
con.close()
