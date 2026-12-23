import sqlite3
c=sqlite3.connect(":memory:"); c.execute("CREATE TABLE pesanan(bulan TEXT,pelanggan TEXT,kategori TEXT,total INT)")
rows=[("2026-11","A","buku",100),("2026-11","B","kopi",300),("2026-12","A","buku",200),("2026-12","C","kopi",50),("2026-12","B","kopi",400)]
c.executemany("INSERT INTO pesanan VALUES(?,?,?,?)",rows)
per_bulan=c.execute("SELECT bulan,SUM(total) FROM pesanan GROUP BY bulan ORDER BY bulan").fetchall()
top=c.execute("SELECT pelanggan,SUM(total) s FROM pesanan GROUP BY pelanggan ORDER BY s DESC LIMIT 5").fetchall()
rata=c.execute("SELECT kategori,AVG(total) FROM pesanan GROUP BY kategori").fetchall()
diatas=c.execute("SELECT kategori,SUM(total) FROM pesanan GROUP BY kategori HAVING SUM(total)>400").fetchall()
print(per_bulan,top,rata,diatas)
assert per_bulan==[("2026-11",400),("2026-12",650)] and diatas==[("kopi",750)]
print("OK 455 HAVING menyaring grup")
