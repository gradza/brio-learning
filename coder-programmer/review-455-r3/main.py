# 455 SQL Analisis Data (review ronde 3): laporan pendapatan yang menggandakan.
import sqlite3
con = sqlite3.connect(":memory:")
con.executescript("""
CREATE TABLE pelanggan(id INTEGER, nama TEXT);
CREATE TABLE pesanan(id INTEGER, pelanggan_id INTEGER, tanggal TEXT, status TEXT, total_bayar INTEGER);
CREATE TABLE detail_pesanan(id INTEGER, pesanan_id INTEGER, kategori TEXT, subtotal INTEGER);
INSERT INTO pelanggan VALUES (1,'Ani'),(2,'Budi'),(3,'Citra'),(4,'Dodi');
INSERT INTO pesanan VALUES
 (10,1,'2026-12-01','selesai',300000),(11,1,'2026-12-02','selesai',100000),
 (12,2,'2026-12-01','selesai',80000),(13,2,'2026-12-03','dibatalkan',999000),
 (14,3,'2026-12-04','selesai',50000),(15,3,'2026-12-05','selesai',70000);
INSERT INTO detail_pesanan VALUES
 (1,10,'makanan',150000),(2,10,'minuman',100000),(3,10,'lain',50000),
 (4,11,'makanan',100000),(5,12,'makanan',80000),(6,13,'lain',999000),
 (7,14,'minuman',50000),(8,15,'makanan',40000),(9,15,'minuman',30000),
 (10,12,'minuman',0);
""")
# Dodi (4) belum pernah memesan; pesanan 10 punya 3 detail; 13 dibatalkan.
naif = con.execute("""
 SELECT pl.nama, SUM(p.total_bayar) FROM pelanggan pl
 JOIN pesanan p ON p.pelanggan_id=pl.id
 JOIN detail_pesanan d ON d.pesanan_id=p.id
 WHERE p.status='selesai' GROUP BY pl.nama ORDER BY 2 DESC""").fetchall()
print("NAIF (menggandakan):", naif)
# Ani naif: 300000x3 + 100000 = 1.000.000 (seharusnya 400.000)
assert dict(naif)["Ani"] == 1000000

cara_a = con.execute("""
 WITH per_pesanan AS (
   SELECT p.id, p.pelanggan_id, SUM(d.subtotal) AS total
   FROM pesanan p JOIN detail_pesanan d ON d.pesanan_id=p.id
   WHERE p.status='selesai' GROUP BY p.id, p.pelanggan_id)
 SELECT pl.nama, COALESCE(SUM(pp.total),0) FROM pelanggan pl
 LEFT JOIN per_pesanan pp ON pp.pelanggan_id=pl.id
 GROUP BY pl.nama ORDER BY 2 DESC""").fetchall()
cara_b = con.execute("""
 SELECT pl.nama, COALESCE(SUM(d.subtotal),0) FROM pelanggan pl
 LEFT JOIN pesanan p ON p.pelanggan_id=pl.id AND p.status='selesai'
 LEFT JOIN detail_pesanan d ON d.pesanan_id=p.id
 GROUP BY pl.nama ORDER BY 2 DESC""").fetchall()
print("Perbaikan A (CTE):", cara_a); print("Perbaikan B (SUM subtotal):", cara_b)
assert cara_a == cara_b
rekonsiliasi = con.execute(
 "SELECT SUM(total_bayar) FROM pesanan WHERE status='selesai'").fetchone()[0]
print("total A", sum(v for _, v in cara_a), "total B", sum(v for _, v in cara_b),
      "rekonsiliasi tanpa JOIN", rekonsiliasi)
assert sum(v for _, v in cara_a) == sum(v for _, v in cara_b) == rekonsiliasi == 600000

akhir = con.execute("""
 WITH per_pesanan AS (
   SELECT p.id, p.pelanggan_id, SUM(d.subtotal) AS total
   FROM pesanan p JOIN detail_pesanan d ON d.pesanan_id=p.id
   WHERE p.status='selesai' GROUP BY p.id, p.pelanggan_id)
 SELECT pl.nama, COALESCE(SUM(pp.total),0) AS pendapatan,
        COUNT(pp.id) AS jumlah_pesanan,
        COALESCE(AVG(pp.total),0) AS rata_rata_per_pesanan
 FROM pelanggan pl LEFT JOIN per_pesanan pp ON pp.pelanggan_id=pl.id
 GROUP BY pl.nama ORDER BY pendapatan DESC""").fetchall()
for r in akhir: print(r)
assert akhir[0] == ("Ani", 400000, 2, 200000.0)
assert ("Dodi", 0, 0, 0) in akhir  # tanpa pesanan tetap tampil
print("""Penjelasan: JOIN satu-ke-banyak menggandakan baris pesanan sebanyak
jumlah detailnya, sehingga SUM(total_bayar) menghitung nilai pesanan berulang
(pesanan 10 terhitung 3x). Agregasi detail per pesanan dulu (CTE) atau SUM
subtotal langsung mencegah penggandaan karena tiap rupiah dihitung sekali.
Penyaringan status di CTE/ON menjaga pelanggan nol tidak hilang dari LEFT JOIN.""")
print("455 r3 PASS: naif vs benar ditunjukkan, dua perbaikan sama, rekonsiliasi cocok, nol tampil")
