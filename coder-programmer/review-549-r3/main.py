"""Migrasi aman tabel berisi data (sqlite3 stdlib, pola ORM): tambah slug+status,
backfill slug, NOT NULL+UNIQUE via rebuild tabel, index gabungan, rollback."""
import re, sqlite3

def slugify(judul):
    return re.sub(r"\s+", "-", judul.strip().lower())

db = sqlite3.connect(":memory:")
# migrasi awal (tidak diedit lagi sesudah ini)
db.execute("CREATE TABLE articles(id INTEGER PRIMARY KEY, title TEXT, body TEXT, created_at TEXT)")
contoh = [("Belajar Python Dasar", "isi1", "2026-12-01"), ("Tips Migrasi Aman", "isi2", "2026-12-02"),
          ("ORM Untuk Pemula", "isi3", "2026-12-03"), ("Deploy Tanpa Drama", "isi4", "2026-12-04"),
          ("Review Kode Yang Baik", "isi5", "2026-12-05")]
db.executemany("INSERT INTO articles(title,body,created_at) VALUES(?,?,?)", contoh)
db.commit()

def migrasi_slug_status():
    db.execute("ALTER TABLE articles ADD COLUMN slug TEXT")
    db.execute("ALTER TABLE articles ADD COLUMN status TEXT DEFAULT 'draft'")
    for id_, title in db.execute("SELECT id,title FROM articles").fetchall():
        db.execute("UPDATE articles SET slug=? WHERE id=?", (slugify(title), id_))
    # jadikan slug NOT NULL UNIQUE: rebuild tabel (sqlite tak bisa ubah constraint)
    db.executescript("""
      CREATE TABLE articles_baru(id INTEGER PRIMARY KEY, title TEXT, body TEXT,
        created_at TEXT, slug TEXT NOT NULL UNIQUE, status TEXT DEFAULT 'draft');
      INSERT INTO articles_baru SELECT id,title,body,created_at,slug,status FROM articles;
      DROP TABLE articles; ALTER TABLE articles_baru RENAME TO articles;
      CREATE INDEX idx_articles_status_created ON articles(status, created_at);
    """)
    db.commit()

def rollback_slug_status():
    db.executescript("""
      DROP INDEX idx_articles_status_created;
      CREATE TABLE articles_lama(id INTEGER PRIMARY KEY, title TEXT, body TEXT, created_at TEXT);
      INSERT INTO articles_lama SELECT id,title,body,created_at FROM articles;
      DROP TABLE articles; ALTER TABLE articles_lama RENAME TO articles;
    """)
    db.commit()

migrasi_slug_status()
slugs = [r[0] for r in db.execute("SELECT slug FROM articles ORDER BY id")]
assert slugs[0] == "belajar-python-dasar" and len(set(slugs)) == 5
# model ORM mini: slug/status bisa diisi
db.execute("INSERT INTO articles(title,body,created_at,slug,status) VALUES(?,?,?,?,?)",
           ("Artikel Baru", "isi6", "2026-12-06", "artikel-baru", "published"))
db.commit()
terbit = [r[0] for r in db.execute(
    "SELECT title FROM articles WHERE status='published' ORDER BY created_at DESC")]
assert terbit == ["Artikel Baru"]
try:
    db.execute("INSERT INTO articles(title,slug) VALUES('Duplikat','artikel-baru')")
    raise AssertionError("slug duplikat harus ditolak")
except sqlite3.IntegrityError:
    db.rollback()

rollback_slug_status()
kolom = [r[1] for r in db.execute("PRAGMA table_info(articles)")]
assert "slug" not in kolom and "status" not in kolom
assert db.execute("SELECT COUNT(*) FROM articles").fetchone()[0] == 6
assert db.execute("SELECT title FROM articles WHERE id=1").fetchone()[0] == "Belajar Python Dasar"

migrasi_slug_status()  # jalan lagi sesudah rollback, backfill benar
assert db.execute("SELECT slug FROM articles WHERE id=1").fetchone()[0] == "belajar-python-dasar"
print("549 r3 PASS slugs:", slugs)
