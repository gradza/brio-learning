# Pengganti Prisma: migrasi SQL berurutan sqlite, reproduksi di DB kedua
import sqlite3,os
os.makedirs("migrations",exist_ok=True)
m1="CREATE TABLE pasien(id INTEGER PRIMARY KEY,nama TEXT,email TEXT UNIQUE);CREATE TABLE janji(id INTEGER PRIMARY KEY,tanggal TEXT,status TEXT,pasienId INT REFERENCES pasien(id));"
m2="ALTER TABLE janji ADD COLUMN kodeBooking TEXT;ALTER TABLE janji ADD COLUMN catatan TEXT;"
m3="CREATE UNIQUE INDEX idx_kode ON janji(kodeBooking);"
for i,m in enumerate([m1,m2,m3],1): open(f"migrations/00{i}.sql","w").write(m)
def bangun():
 c=sqlite3.connect(":memory:"); c.executescript(m1)
 c.executemany("INSERT INTO pasien VALUES(?,?,?)",[(1,"A","[EMAIL-REDACTED]"),(2,"B","[EMAIL-REDACTED]"),(3,"C","[EMAIL-REDACTED]")])
 c.executemany("INSERT INTO janji VALUES(?,?,?,?)",[(1,"2026-12-20","TERJADWAL",1),(2,"2026-12-19","TERJADWAL",2),(3,"2026-12-21","BATAL",3),(4,"2026-12-22","SELESAI",1),(5,"2026-12-23","TERJADWAL",3)])
 c.executescript(m2)
 for (i,) in c.execute("SELECT id FROM janji"): c.execute("UPDATE janji SET kodeBooking=? WHERE id=?",(f"BK-{i:03d}",i))
 c.executescript(m3); return c
for label in ["db1","db2-reproduksi"]:
 c=bangun()
 rows=c.execute("""SELECT j.tanggal,j.kodeBooking,p.nama,p.email FROM janji j JOIN pasien p ON p.id=j.pasienId
  WHERE j.status='TERJADWAL' AND j.tanggal BETWEEN '2026-12-19' AND '2026-12-23' ORDER BY j.tanggal""").fetchall()
 print(label,rows); assert len(rows)==3 and rows[0][1]=="BK-002"
print("OK 421 r3")
