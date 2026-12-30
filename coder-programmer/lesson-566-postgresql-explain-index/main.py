import sqlite3, time
con=sqlite3.connect(":memory:"); cur=con.cursor()
cur.execute("CREATE TABLE pesanan(id INTEGER PRIMARY KEY, pelanggan_id INT, total INT, dibuat_pada TEXT)")
cur.executemany("INSERT INTO pesanan VALUES(?,?,?,?)",
  [(i, i%500, i*10, f"2026-12-{(i%28)+1:02d}") for i in range(1,10001)])
q="SELECT id,total FROM pesanan WHERE pelanggan_id=42 ORDER BY dibuat_pada DESC"
def plan(): return " | ".join(r[3] for r in cur.execute("EXPLAIN QUERY PLAN "+q))
def timed():
    t=time.perf_counter()
    for _ in range(50): rows=cur.execute(q).fetchall()
    return (time.perf_counter()-t)*1000/50, len(rows)
p1=plan(); t1,n=timed()
cur.execute("CREATE INDEX idx_pesanan_pelanggan_tanggal ON pesanan(pelanggan_id, dibuat_pada DESC)")
p2=plan(); t2,_=timed()
print(f"sebelum: {p1}  {t1:.3f} ms/query, {n} baris")
print(f"sesudah: {p2}  {t2:.3f} ms/query")
assert n==20 and "SCAN" in p1.upper() and "INDEX" in p2.upper()
print("566 PASS index gabungan dipakai planner")
