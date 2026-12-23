# 455 SQL Analisis Data (review ronde 2): laporan per pelanggan, SQLite nyata.
# Prediksi: Ani (multi-item selesai) 2 pesanan selesai total 350 rata2 175;
# Citra tanpa pesanan selesai tampil 0/0/0.
import sqlite3
con = sqlite3.connect(":memory:")
con.executescript("""
CREATE TABLE pelanggan(id INTEGER, nama TEXT, kota TEXT);
CREATE TABLE pesanan(id INTEGER, pelanggan_id INTEGER, tanggal TEXT, status TEXT);
CREATE TABLE item_pesanan(pesanan_id INTEGER, produk TEXT, kategori TEXT,
                          jumlah INTEGER, harga_satuan INTEGER);
INSERT INTO pelanggan VALUES (1,'Ani','Jakarta'),(2,'Budi','Bandung'),(3,'Citra','Surabaya');
INSERT INTO pesanan VALUES (10,1,'2026-12-01','selesai'),(11,1,'2026-12-02','selesai'),
 (12,1,'2026-12-03','batal'),(13,2,'2026-12-01','selesai'),(14,3,'2026-12-04','menunggu');
INSERT INTO item_pesanan VALUES
 (10,'Kopi','minuman',2,50000),(10,'Roti','makanan',1,25000),(10,'Teh','minuman',1,25000),
 (11,'Susu','minuman',2,100000),(12,'Emas','lain',1,1000000),
 (13,'Buku','lain',1,80000),(14,'Pena','lain',1,5000);
""")
query = """
WITH per_pesanan AS (  -- agregasi item dulu: 1 baris per pesanan selesai
  SELECT p.id, p.pelanggan_id, SUM(i.jumlah * i.harga_satuan) AS total
  FROM pesanan p JOIN item_pesanan i ON i.pesanan_id = p.id
  WHERE p.status = 'selesai'
  GROUP BY p.id, p.pelanggan_id
)
SELECT pl.nama, pl.kota,
       COUNT(pp.id) AS jumlah_pesanan_selesai,
       COALESCE(SUM(pp.total), 0) AS total_belanja_selesai,
       COALESCE(AVG(pp.total), 0) AS rata_rata_per_pesanan_selesai
FROM pelanggan pl
LEFT JOIN per_pesanan pp ON pp.pelanggan_id = pl.id
GROUP BY pl.id, pl.nama, pl.kota
ORDER BY total_belanja_selesai DESC, pl.nama ASC;
"""
rows = con.execute(query).fetchall()
for r in rows: print(r)
# Ani: pesanan 10 = 150000 (3 item), 11 = 200000 -> 2 pesanan, 350000, rata2 175000
assert rows[0] == ("Ani", "Jakarta", 2, 350000, 175000.0)
assert rows[1] == ("Budi", "Bandung", 1, 80000, 80000.0)
assert rows[2] == ("Citra", "Surabaya", 0, 0, 0)
total_laporan = sum(r[3] for r in rows)
total_langsung = con.execute("""
  SELECT SUM(i.jumlah*i.harga_satuan) FROM item_pesanan i
  JOIN pesanan p ON p.id=i.pesanan_id WHERE p.status='selesai'""").fetchone()[0]
print("total laporan", total_laporan, "== total langsung", total_langsung)
assert total_laporan == total_langsung == 430000
print("""Penjelasan: status='selesai' di WHERE sesudah LEFT JOIN membuang baris
pelanggan yang pasangannya NULL, sehingga LEFT JOIN berubah seperti INNER JOIN
dan pelanggan nol hilang; karena itu penyaringan dilakukan di CTE sebelum join.
Rata-rata level item menyesatkan karena pesanan multi-item dihitung berkali-kali,
bukan sebagai satu pesanan. Agregasi per pesanan dulu menjaga COUNT dan AVG benar.""")
print("455 r2 PASS: semua pelanggan tampil, nol bukan NULL, rata2 per pesanan, total cocok")
