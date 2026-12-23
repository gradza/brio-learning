import sqlite3
MIGRASI=[(1,"CREATE TABLE pengguna(id INTEGER PRIMARY KEY,nama TEXT NOT NULL)"),
         (2,"ALTER TABLE pengguna ADD COLUMN email TEXT"),
         (3,"CREATE INDEX idx_pengguna_email ON pengguna(email)")]
def migrasi(db):
    db.execute("CREATE TABLE IF NOT EXISTS schema_version(versi INTEGER)")
    cur=db.execute("SELECT COALESCE(MAX(versi),0) FROM schema_version").fetchone()[0]
    for versi,sql in MIGRASI:
        if versi>cur:
            db.execute(sql); db.execute("INSERT INTO schema_version VALUES(?)",(versi,))
    db.commit(); return db.execute("SELECT MAX(versi) FROM schema_version").fetchone()[0]
if __name__=="__main__":
    db=sqlite3.connect(":memory:")
    assert migrasi(db)==3 and migrasi(db)==3  # idempoten: jalan 2x aman
    db.execute("INSERT INTO pengguna(nama,email) VALUES(?,?)",("Brio","[EMAIL-REDACTED]"))
    assert db.execute("SELECT nama FROM pengguna WHERE email=?",("[EMAIL-REDACTED]",)).fetchone()[0]=="Brio"
    print("421 OK migrasi berversi 1->3 idempoten (SQLite nyata, pola ORM/migration)")
