import sqlite3
con=sqlite3.connect(":memory:"); con.execute("PRAGMA foreign_keys=ON")
sql=open("toko.sql").read(); setup,_,rest=sql.partition("-- (1)")
con.executescript(setup)
qs=[q[q.index("SELECT"):] for q in rest.split(";") if "SELECT" in q]
r=[con.execute(q).fetchall() for q in qs]
assert r[0][0]==("Buku A",590000,3),r[0]
assert r[1]==[("Buku E",)],r[1]
assert r[2]==[("Ani",740000)],r[2]
assert len(r[3])==3,r[3]
try:
    con.execute("INSERT INTO detail_pesanan VALUES (1,999,1,1000)"); assert False
except sqlite3.IntegrityError as e:
    print("(5) FK ditolak:",e)
print("534 r3 PASS",r)
