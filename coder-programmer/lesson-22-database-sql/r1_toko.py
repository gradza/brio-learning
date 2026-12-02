"""L22 — Database Relasional dan SQL Dasar (Putaran 1)
Versi Python (modul sqlite3 bawaan) dari r1_toko.sql:
membuat r1_toko.db, mengisi 3 tabel, lalu menjalankan 2 query latihan.
Jalankan: python3 r1_toko.py
"""
import os
import sqlite3

DB = os.path.join(os.path.dirname(os.path.abspath(__file__)), "r1_toko.db")
if os.path.exists(DB):
    os.remove(DB)

con = sqlite3.connect(DB)
con.execute("PRAGMA foreign_keys = ON")
cur = con.cursor()

cur.executescript("""
CREATE TABLE pelanggan (
  id    INTEGER PRIMARY KEY,
  nama  TEXT NOT NULL,
  email TEXT UNIQUE
);
CREATE TABLE produk (
  id    INTEGER PRIMARY KEY,
  nama  TEXT NOT NULL,
  harga INTEGER NOT NULL CHECK (harga >= 0)
);
CREATE TABLE pesanan (
  id           INTEGER PRIMARY KEY,
  pelanggan_id INTEGER NOT NULL,
  produk_id    INTEGER NOT NULL,
  jumlah       INTEGER NOT NULL DEFAULT 1,
  total        INTEGER NOT NULL,
  FOREIGN KEY (pelanggan_id) REFERENCES pelanggan(id),
  FOREIGN KEY (produk_id)    REFERENCES produk(id)
);
""")

cur.executemany("INSERT INTO pelanggan VALUES (?, ?, ?)", [
    (1, "Ayu", "[EMAIL-REDACTED]"),
    (2, "Budi", "[EMAIL-REDACTED]"),
    (3, "Citra", "[EMAIL-REDACTED]"),
    (4, "Dedi", "[EMAIL-REDACTED]"),
])
cur.executemany("INSERT INTO produk VALUES (?, ?, ?)", [
    (1, "Buku Python", 75000),
    (2, "Buku JavaScript", 85000),
    (3, "Pensil 2B", 5000),
    (4, "Tas Ransel", 250000),
])
cur.executemany("INSERT INTO pesanan VALUES (?, ?, ?, ?, ?)", [
    (1, 1, 1, 2, 150000),
    (2, 1, 4, 1, 250000),
    (3, 2, 2, 1, 85000),
    (4, 3, 3, 4, 20000),
    (5, 4, 4, 1, 250000),
    (6, 2, 1, 1, 75000),
])
con.commit()

print("== Jumlah baris tiap tabel ==")
for tabel in ("pelanggan", "produk", "pesanan"):
    print(f"{tabel}: {cur.execute(f'SELECT COUNT(*) FROM {tabel}').fetchone()[0]}")

print("\n== Query 1: nama pelanggan + total pesanan > Rp100.000 (JOIN) ==")
for nama, total in cur.execute("""
    SELECT pelanggan.nama, pesanan.total
    FROM pelanggan
    JOIN pesanan ON pelanggan.id = pesanan.pelanggan_id
    WHERE pesanan.total > 100000
    ORDER BY pesanan.total DESC
"""):
    print(f"{nama}: Rp{total:,}")

print("\n== Query 2: produk paling mahal ==")
print(cur.execute("SELECT nama, harga FROM produk ORDER BY harga DESC LIMIT 1").fetchone())

con.close()
print("\nDatabase tersimpan di r1_toko.db")
