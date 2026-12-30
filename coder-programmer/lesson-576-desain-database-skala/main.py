import sqlite3
con=sqlite3.connect(":memory:"); cur=con.cursor()
cur.execute("CREATE TABLE pesanan(id INTEGER PRIMARY KEY, total INT, dibuat_pada TEXT)")
cur.executemany("INSERT INTO pesanan VALUES(?,?,?)",
  [(i,i*100,f"2026-{(i%12)+1:02d}-{(i%28)+1:02d}T{i%24:02d}:00") for i in range(1,20001)])
cur.execute("CREATE INDEX idx_pesanan_dibuat_id ON pesanan(dibuat_pada DESC, id DESC)")
halaman1=cur.execute("SELECT id,dibuat_pada FROM pesanan ORDER BY dibuat_pada DESC,id DESC LIMIT 20").fetchall()
kursor=halaman1[-1]
# data baru masuk di antara halaman (penyebab OFFSET bergeser)
cur.execute("INSERT INTO pesanan VALUES(99999,1,'2027-01-01T00:00')")
halaman2=cur.execute("SELECT id,dibuat_pada FROM pesanan WHERE (dibuat_pada,id)<(?,?) ORDER BY dibuat_pada DESC,id DESC LIMIT 20",
                     (kursor[1],kursor[0])).fetchall()
ids1={r[0] for r in halaman1}; ids2={r[0] for r in halaman2}
print("hal1 terakhir:",kursor,"hal2 pertama:",halaman2[0],"tumpang tindih:",ids1&ids2)
assert len(halaman1)==len(halaman2)==20 and not (ids1&ids2) and 99999 not in ids2
plan=" | ".join(r[3] for r in cur.execute(
 "EXPLAIN QUERY PLAN SELECT id FROM pesanan WHERE (dibuat_pada,id)<('2026-12-01',5) ORDER BY dibuat_pada DESC,id DESC LIMIT 20"))
print("plan:",plan); assert "INDEX" in plan.upper()
print("576 PASS cursor pagination stabil + index gabungan")
