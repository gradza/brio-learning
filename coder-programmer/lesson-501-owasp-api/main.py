"""501: broken access control + injection, sebelum vs sesudah (sqlite nyata)."""
import sqlite3
db = sqlite3.connect(":memory:")
db.execute("CREATE TABLE pesanan(id INTEGER, pemilik TEXT, total INTEGER)")
db.executemany("INSERT INTO pesanan VALUES(?,?,?)", [(1,"andi",50000),(2,"budi",75000)])

def rentan(pengguna, id_pesanan):       # tanpa cek kepemilikan, string-format SQL
    return db.execute(f"SELECT * FROM pesanan WHERE id={id_pesanan}").fetchone()
def aman(pengguna, id_pesanan):         # cek pemilik di server + parameter
    if not isinstance(id_pesanan, int):
        return None                     # input berformat salah ditolak
    return db.execute("SELECT * FROM pesanan WHERE id=? AND pemilik=?",
                      (id_pesanan, pengguna)).fetchone()

# Andi mengakses pesanan Budi (id 2)
print("rentan andi->pesanan2:", rentan("andi", 2))
print("aman   andi->pesanan2:", aman("andi", 2))
print("aman   budi->pesanan2:", aman("budi", 2))
print("aman   input salah  :", aman("andi", "2 OR 1=1"))
assert rentan("andi", 2) is not None            # celah terbukti
assert aman("andi", 2) is None                  # tertutup
assert aman("budi", 2)[2] == 75000              # pemilik tetap bisa
assert aman("andi", "2 OR 1=1") is None         # injection ditolak
print("501 OK")
