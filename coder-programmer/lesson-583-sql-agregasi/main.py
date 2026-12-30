
# SQL analisis: GROUP BY + HAVING vs WHERE, sqlite3 stdlib, 15 baris.
import sqlite3
con=sqlite3.connect(":memory:")
con.execute("CREATE TABLE transaksi (id INTEGER, kategori TEXT, pelanggan TEXT, total INTEGER, status TEXT, tanggal TEXT)")
data=[("makanan","ani",50000),("makanan","budi",75000),("makanan","ani",60000),
      ("minuman","ani",20000),("minuman","citra",30000),("minuman","budi",25000),
      ("elektronik","dedi",1500000),("elektronik","ani",2000000),
      ("pakaian","citra",300000),("pakaian","budi",250000),("pakaian","citra",150000),
      ("makanan","dedi",90000),("minuman","dedi",15000),("elektronik","budi",500000),
      ("pakaian","ani",100000)]
con.executemany("INSERT INTO transaksi VALUES (?,?,?,?, 'selesai','2026-01-15')",
                [(i+1,k,p,t) for i,(k,p,t) in enumerate(data)])
con.execute("INSERT INTO transaksi VALUES (99,'elektronik','ani',9999999,'batal','2026-01-15')")

def q(sql): return con.execute(sql).fetchall()
if __name__=="__main__":
    omzet=q("""SELECT kategori,COUNT(*),SUM(total),ROUND(AVG(total),0) FROM transaksi
               WHERE status='selesai' GROUP BY kategori ORDER BY SUM(total) DESC""")
    print("omzet per kategori:",omzet)
    assert omzet[0][0]=="elektronik" and omzet[0][2]==4000000  # batal 9.999.999 tersaring WHERE
    assert dict((k,c) for k,c,_,_ in omzet)=={"makanan":4,"minuman":4,"elektronik":3,"pakaian":4}
    terbesar=q("""SELECT pelanggan,SUM(total) s FROM transaksi WHERE status='selesai'
                  GROUP BY pelanggan ORDER BY s DESC LIMIT 1""")[0]
    assert terbesar==("ani",50000+60000+20000+2000000+100000), terbesar
    ramai=q("""SELECT kategori,COUNT(*) c FROM transaksi WHERE status='selesai'
               GROUP BY kategori HAVING COUNT(*)>2 ORDER BY kategori""")
    assert [r[0] for r in ramai]==["elektronik","makanan","minuman","pakaian"]
    sepi=q("""SELECT kategori FROM transaksi WHERE status='selesai'
              GROUP BY kategori HAVING SUM(total)>1000000""")
    assert sepi==[("elektronik",)]
    print("OK 583: omzet/kategori, pelanggan terbesar ani, HAVING menyaring grup")
