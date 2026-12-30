"""Migrasi terkontrol ala ORM di sqlite3 stdlib (ORM sungguhan tidak dipasang di VM).
Migrasi 1: authors+books FK. Migrasi 2: isbn unik + index title. Rollback 1 langkah."""
import sqlite3

MIGRASI = [
    ("001_authors_books",
     ["CREATE TABLE authors(id INTEGER PRIMARY KEY, name TEXT NOT NULL, email TEXT UNIQUE NOT NULL)",
      "CREATE TABLE books(id INTEGER PRIMARY KEY, title TEXT NOT NULL, published_year INTEGER, "
      "author_id INTEGER NOT NULL REFERENCES authors(id))"],
     ["DROP TABLE books", "DROP TABLE authors"]),
    ("002_isbn_index",
     ["ALTER TABLE books ADD COLUMN isbn TEXT",
      "CREATE UNIQUE INDEX uq_books_isbn ON books(isbn)",  # sqlite: UNIQUE via index
      "CREATE INDEX idx_books_title ON books(title)"],
     ["DROP INDEX idx_books_title", "DROP INDEX uq_books_isbn",
      "ALTER TABLE books DROP COLUMN isbn"]),
]

def migrate(db, target):
    db.execute("CREATE TABLE IF NOT EXISTS _migrations(name TEXT PRIMARY KEY)")
    done = [r[0] for r in db.execute("SELECT name FROM _migrations ORDER BY rowid")]
    while len(done) < target:
        name, up, _ = MIGRASI[len(done)]
        for sql in up: db.execute(sql)
        db.execute("INSERT INTO _migrations VALUES(?)", (name,)); done.append(name)
    while len(done) > target:  # rollback satu langkah tiap iterasi
        name, _, down = MIGRASI[len(done) - 1]
        for sql in down: db.execute(sql)
        db.execute("DELETE FROM _migrations WHERE name=?", (name,)); done.pop()
    db.commit()

db = sqlite3.connect(":memory:")
db.execute("PRAGMA foreign_keys=ON")
migrate(db, 1)
db.execute("INSERT INTO authors VALUES(1,'Pramoedya','[EMAIL-REDACTED]')")
db.executemany("INSERT INTO books(id,title,published_year,author_id) VALUES(?,?,?,1)",
               [(1, "Bumi Manusia", 1980), (2, "Anak Semua Bangsa", 1980)])
db.commit()
buku = [r[0] for r in db.execute(
    "SELECT b.title FROM books b JOIN authors a ON a.id=b.author_id WHERE a.id=1 ORDER BY b.id")]
assert buku == ["Bumi Manusia", "Anak Semua Bangsa"], buku  # relasi 1-ke-banyak

migrate(db, 2)
db.execute("UPDATE books SET isbn='978-1' WHERE id=1")
db.execute("UPDATE books SET isbn='978-2' WHERE id=2"); db.commit()
try:
    db.execute("INSERT INTO books(id,title,author_id,isbn) VALUES(3,'Duplikat',1,'978-1')")
    raise AssertionError("isbn duplikat harus ditolak")
except sqlite3.IntegrityError:
    db.rollback()

migrate(db, 1)  # rollback migrasi 2 saja
kolom = [r[1] for r in db.execute("PRAGMA table_info(books)")]
assert "isbn" not in kolom
assert db.execute("SELECT COUNT(*) FROM books").fetchone()[0] == 2  # data lama utuh
assert db.execute("SELECT COUNT(*) FROM authors").fetchone()[0] == 1

migrate(db, 2)  # migrasi lagi
kolom = [r[1] for r in db.execute("PRAGMA table_info(books)")]
assert "isbn" in kolom
print("549 r2 PASS relasi:", buku)
