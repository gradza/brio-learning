#!/usr/bin/env python3
"""L22 — Database Relasional dan SQL Dasar (Putaran 2)
Perpustakaan Mini: sama dengan review2_perpustakaan.sql, via modul sqlite3 bawaan.
Jalankan: python3 review2_perpustakaan.py
Menghasilkan review2_perpustakaan.db (dibuat ulang dari nol setiap jalan)."""
import os
import sqlite3

DB = os.path.join(os.path.dirname(os.path.abspath(__file__)), "review2_perpustakaan.db")
SQL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "review2_perpustakaan.sql")

if os.path.exists(DB):
    os.remove(DB)

con = sqlite3.connect(DB)
con.execute("PRAGMA foreign_keys = ON")
with open(SQL, encoding="utf-8") as f:
    con.executescript(f.read())

cur = con.cursor()

print("--- Q3: peminjaman aktif (JOIN tiga tabel) ---")
for row in cur.execute(
    """SELECT a.nama, b.judul, p.tanggal_pinjam
       FROM peminjaman p
       JOIN anggota a ON a.anggota_id = p.anggota_id
       JOIN buku b ON b.buku_id = p.buku_id
       WHERE p.status = 'dipinjam'
       ORDER BY p.tanggal_pinjam ASC"""
):
    print(row)

print("--- Q4: jumlah pinjaman per anggota (LEFT JOIN + GROUP BY) ---")
for row in cur.execute(
    """SELECT a.nama, COUNT(p.peminjaman_id)
       FROM anggota a
       LEFT JOIN peminjaman p ON p.anggota_id = a.anggota_id
       GROUP BY a.anggota_id, a.nama
       ORDER BY a.anggota_id"""
):
    print(row)

print("--- Q5: buku yang belum pernah dipinjam ---")
for row in cur.execute(
    """SELECT b.judul, b.penulis
       FROM buku b
       LEFT JOIN peminjaman p ON p.buku_id = b.buku_id
       WHERE p.peminjaman_id IS NULL"""
):
    print(row)

print("--- Jumlah baris ---")
for tabel in ("anggota", "buku", "peminjaman"):
    print(tabel, cur.execute(f"SELECT COUNT(*) FROM {tabel}").fetchone()[0])

con.close()
print("OK — database tersimpan di", DB)
