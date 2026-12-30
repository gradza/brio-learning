import sqlite3
MIGRATIONS=[
 (1,"create products",
  "CREATE TABLE products(id INTEGER PRIMARY KEY AUTOINCREMENT,nama TEXT NOT NULL,harga INTEGER NOT NULL,stok INTEGER NOT NULL)",
  "DROP TABLE products"),
 (2,"add kategori","ALTER TABLE products ADD COLUMN kategori TEXT DEFAULT 'umum'",
  "ALTER TABLE products DROP COLUMN kategori"),
]
class Migrator:
    def __init__(self,db):
        self.db=db; db.execute("CREATE TABLE IF NOT EXISTS schema_migrations(version INTEGER PRIMARY KEY)")
    def applied(self): return [r[0] for r in self.db.execute("SELECT version FROM schema_migrations ORDER BY version")]
    def up(self,target=None):
        for v,name,up,down in MIGRATIONS:
            if v not in self.applied() and (target is None or v<=target):
                self.db.execute(up); self.db.execute("INSERT INTO schema_migrations VALUES(?)",(v,))
        self.db.commit()
    def down_one(self):
        v=max(self.applied()); down=[m[3] for m in MIGRATIONS if m[0]==v][0]
        self.db.execute(down); self.db.execute("DELETE FROM schema_migrations WHERE version=?",(v,)); self.db.commit()
class Product:  # ORM mini: objek <-> baris
    def __init__(self,db): self.db=db
    def create(self,nama,harga,stok,kategori="umum"):
        c=self.db.execute("INSERT INTO products(nama,harga,stok,kategori) VALUES(?,?,?,?)",(nama,harga,stok,kategori)); self.db.commit(); return c.lastrowid
    def find_all(self): return self.db.execute("SELECT nama,harga,stok,kategori FROM products ORDER BY id").fetchall()
if __name__=="__main__":
    db=sqlite3.connect(":memory:"); m=Migrator(db); m.up()
    assert m.applied()==[1,2]
    p=Product(db); p.create("Kopi",15000,10,"minuman")
    assert p.find_all()==[("Kopi",15000,10,"minuman")]
    m.down_one(); assert m.applied()==[1]
    cols=[r[1] for r in db.execute("PRAGMA table_info(products)")]; assert "kategori" not in cols
    m.up(); assert m.applied()==[1,2]
    cols=[r[1] for r in db.execute("PRAGMA table_info(products)")]; assert "kategori" in cols
    print("549 OK migrasi up/rollback/re-up, ORM mini sqlite")
