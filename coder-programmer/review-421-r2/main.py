# Pengganti Prisma: sqlite3 + berkas migrasi SQL berurutan
import sqlite3,os
os.makedirs("migrations",exist_ok=True)
m1="CREATE TABLE penulis(id INTEGER PRIMARY KEY,nama TEXT,email TEXT UNIQUE); CREATE TABLE artikel(id INTEGER PRIMARY KEY,judul TEXT,isi TEXT,penulisId INT REFERENCES penulis(id));"
m2="ALTER TABLE artikel ADD COLUMN slug TEXT; ALTER TABLE artikel ADD COLUMN status TEXT DEFAULT 'draft';"
open("migrations/001_buat_penulis_dan_artikel.sql","w").write(m1)
open("migrations/002_tambah_slug_dan_status_artikel.sql","w").write(m2)
c=sqlite3.connect(":memory:"); c.executescript(m1)
c.executemany("INSERT INTO penulis VALUES(?,?,?)",[(1,"A","[EMAIL-REDACTED]"),(2,"B","[EMAIL-REDACTED]")])
c.executemany("INSERT INTO artikel VALUES(?,?,?,?)",[(1,"Judul Satu","x",1),(2,"Judul Dua","y",1),(3,"Judul Tiga","z",2)])
c.executescript(m2)
for i,j in c.execute("SELECT id,judul FROM artikel"):  # backfill slug lama
 c.execute("UPDATE artikel SET slug=? WHERE id=?",(j.lower().replace(" ","-"),i))
c.execute("CREATE UNIQUE INDEX idx_slug ON artikel(slug)")
rows=c.execute("SELECT a.judul,p.nama,a.status FROM artikel a JOIN penulis p ON p.id=a.penulisId WHERE a.status='draft'").fetchall()
print(rows); assert len(rows)==3
try:
 c.execute("INSERT INTO artikel(judul,penulisId,slug) VALUES('Duplikat',1,'judul-satu')"); raise SystemExit("harusnya gagal")
except sqlite3.IntegrityError as e: print("error slug duplikat:",e)
print("OK 421 r2 data lama utuh")
