#!/usr/bin/env python3
"""L22 — Database Relasional dan SQL Dasar (Putaran 3)
Perpustakaan Mini: sama dengan review3_perpustakaan.sql, via modul sqlite3 bawaan.
Jalankan: python3 review3_perpustakaan.py
Menghasilkan review3_perpustakaan.db (dibuat ulang dari nol setiap jalan)."""
import os
import sqlite3

DB = os.path.join(os.path.dirname(os.path.abspath(__file__)), "review3_perpustakaan.db")
SQL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "review3_perpustakaan.sql")

if os.path.exists(DB):
    os.remove(DB)

con = sqlite3.connect(DB)
con.execute("PRAGMA foreign_keys = ON")
with open(SQL, encoding="utf-8") as f:
    con.executescript(f.read())

cur = con.cursor()

print("--- Q3a: buku belum dikembalikan (JOIN tiga tabel) ---")
for row in cur.execute(
    """SELECT a.nama, b.judul, p.tanggal_pinjam
       FROM peminjaman p
       JOIN anggota a ON a.anggota_id = p.anggota_id
       JOIN buku b ON b.buku_id = p.buku_id
       WHERE p.tanggal_kembali IS NULL
       ORDER BY p.tanggal_pinjam ASC"""
):
    print(row)

print("--- Q3b-1: jumlah pinjaman per anggota (LEFT JOIN, termasuk 0) ---")
for row in cur.execute(
    """SELECT a.nama, COUNT(p.peminjaman_id)
       FROM anggota a
       LEFT JOIN peminjaman p ON p.anggota_id = a.anggota_id
       GROUP BY a.anggota_id, a.nama
       ORDER BY a.anggota_id"""
):
    print(row)

print("--- Q3b-2: buku yang belum pernah dipinjam (LEFT JOIN) ---")
for row in cur.execute(
    """SELECT b.judul, b.penulis
       FROM buku b
       LEFT JOIN peminjaman p ON p.buku_id = b.buku_id
       WHERE p.peminjaman_id IS NULL"""
):
    print(row)

print("--- Q3c-1: anggota paling aktif (GROUP BY + ORDER BY DESC) ---")
for row in cur.execute(
    """SELECT a.nama, COUNT(p.peminjaman_id)
       FROM anggota a
       JOIN peminjaman p ON p.anggota_id = a.anggota_id
       GROUP BY a.anggota_id, a.nama
       ORDER BY COUNT(p.peminjaman_id) DESC, a.nama ASC"""
):
    print(row)

print("--- Q3c-2: buku paling sering dipinjam (GROUP BY + ORDER BY DESC) ---")
for row in cur.execute(
    """SELECT b.judul, COUNT(p.peminjaman_id)
       FROM buku b
       JOIN peminjaman p ON p.buku_id = b.buku_id
       GROUP BY b.buku_id, b.judul
       ORDER BY COUNT(p.peminjaman_id) DESC, b.judul ASC"""
):
    print(row)

print("--- Tambahan: peminjaman lewat 14 hari, belum dikembalikan ---")
for row in cur.execute(
    """SELECT a.nama, b.judul, p.tanggal_pinjam,
              CAST(julianday('2026-11-21') - julianday(p.tanggal_pinjam) AS INTEGER)
       FROM peminjaman p
       JOIN anggota a ON a.anggota_id = p.anggota_id
       JOIN buku b ON b.buku_id = p.buku_id
       WHERE p.tanggal_kembali IS NULL
         AND julianday('2026-11-21') - julianday(p.tanggal_pinjam) > 14"""
):
    print(row)

print("--- Jumlah baris ---")
for tabel in ("anggota", "buku", "peminjaman"):
    print(tabel, cur.execute(f"SELECT COUNT(*) FROM {tabel}").fetchone()[0])

con.close()
print("OK — database tersimpan di", DB)
