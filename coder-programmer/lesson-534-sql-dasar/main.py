"""SQLite in-memory (stdlib sqlite3): skema, FK, JOIN, agregasi, parameter aman."""
import sqlite3
con=sqlite3.connect(":memory:"); con.execute("PRAGMA foreign_keys=ON")
con.executescript("""
CREATE TABLE penulis(id INTEGER PRIMARY KEY, nama TEXT NOT NULL);
CREATE TABLE buku(id INTEGER PRIMARY KEY, judul TEXT NOT NULL, harga INTEGER NOT NULL,
  penulis_id INTEGER NOT NULL REFERENCES penulis(id));
""")
con.executemany("INSERT INTO penulis VALUES(?,?)",[(1,"Ani"),(2,"Budi")])
con.executemany("INSERT INTO buku VALUES(?,?,?,?)",
  [(1,"Python Dasar",100000,1),(2,"SQL Lanjut",150000,1),(3,"Web Cepat",80000,2)])
if __name__=="__main__":
    rows=con.execute("""SELECT p.nama, COUNT(*), SUM(b.harga) FROM buku b
      JOIN penulis p ON p.id=b.penulis_id GROUP BY p.nama ORDER BY p.nama""").fetchall()
    assert rows==[("Ani",2,250000),("Budi",1,80000)], rows
    mahal=con.execute("SELECT judul FROM buku WHERE harga>? ORDER BY harga DESC",(90000,)).fetchall()
    assert mahal==[("SQL Lanjut",),("Python Dasar",)]
    # parameter ? mencegah SQL injection: string jahat diperlakukan sebagai data
    assert con.execute("SELECT COUNT(*) FROM buku WHERE judul=?",("x' OR '1'='1",)).fetchone()[0]==0
    try:
        con.execute("INSERT INTO buku VALUES(9,'Hantu',1,999)"); raise AssertionError("FK harus menolak")
    except sqlite3.IntegrityError: pass
    print("534 OK JOIN/GROUP BY/parameter/FK", rows)
