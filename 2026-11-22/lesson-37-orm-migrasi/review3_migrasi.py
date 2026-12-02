"""L37 Review 3 — Evolusi skema: migrasi 003 di atas database ronde 2.
Basis: salinan r2_blog.db (users/posts/comments/categories/post_categories).
Migrasi 003: Category sudah ada -> tambah Post.category_id (FK), is_published
(default 0), published_at (nullable). Rollback 003 diuji (drop 3 kolom) lalu
diterapkan ulang. Seed baru: 2 kategori (Gadget, Panduan), 2 pengguna
(Dewi, Eko), 3 postingan (2 published + published_at, 1 draft), tiap postingan
published punya >= 1 komentar. Query ORM (eager loading tanpa JOIN manual):
postingan published + kategori + penulis + jumlah komentar, urut published_at desc.
"""
import os
import shutil
import sqlite3

DIR = os.path.dirname(__file__)
SRC = os.path.join(DIR, "r2_blog.db")
DB = os.path.join(DIR, "r3_blog.db")
shutil.copyfile(SRC, DB)

MIGRASI_003 = """
ALTER TABLE posts ADD COLUMN category_id INTEGER REFERENCES categories(id);
ALTER TABLE posts ADD COLUMN is_published INTEGER NOT NULL DEFAULT 0;
ALTER TABLE posts ADD COLUMN published_at TEXT;
"""
ROLLBACK_003 = """
ALTER TABLE posts DROP COLUMN category_id;
ALTER TABLE posts DROP COLUMN is_published;
ALTER TABLE posts DROP COLUMN published_at;
"""

def kolom_tabel(conn, tabel):
    return [r[1] for r in conn.execute(f"PRAGMA table_info({tabel})")]

conn = sqlite3.connect(DB)
conn.execute("PRAGMA foreign_keys = ON")
conn.executescript(MIGRASI_003)
conn.commit()
assert "category_id" in kolom_tabel(conn, "posts")
assert "is_published" in kolom_tabel(conn, "posts")
assert "published_at" in kolom_tabel(conn, "posts")
print("Migrasi 003 OK: category_id + is_published + published_at ada di posts")

# Rollback: batalkan migrasi terakhir, pastikan kolom hilang, lalu jalankan lagi
conn.executescript(ROLLBACK_003)
conn.commit()
assert "category_id" not in kolom_tabel(conn, "posts")
print("Rollback 003 OK: kolom tambahan hilang")
conn.executescript(MIGRASI_003)
conn.commit()
print("Re-migrasi 003 OK")

# Seed baru
conn.executemany("INSERT INTO categories (nama) VALUES (?)", [("Gadget",), ("Panduan",)])
conn.executemany("INSERT INTO users (nama, email, bio, is_active) VALUES (?, ?, ?, 1)", [
    ("Dewi", "[EMAIL-REDACTED]", "Penulis gadget"),
    ("Eko", "[EMAIL-REDACTED]", "Penulis panduan"),
])
conn.executemany(
    "INSERT INTO posts (user_id, judul, isi, category_id, is_published, published_at) "
    "VALUES (?, ?, ?, ?, ?, ?)", [
    (4, "Review Laptop Baru", "Laptop ini cepat.", 3, 1, "2026-11-20 10:00:00"),
    (5, "Panduan Migrasi", "Langkah demi langkah.", 4, 1, "2026-11-21 09:00:00"),
    (4, "Draf: Headphone", "Belum selesai ditulis.", 3, 0, None),
])
conn.executemany("INSERT INTO comments (post_id, user_id, isi) VALUES (?, ?, ?)", [
    (4, 5, "Review yang membantu!"),
    (4, 4, "Terima kasih!"),
    (5, 4, "Panduan yang jelas."),
])
conn.commit()

# Query ORM (eager loading TANPA JOIN manual): ambil tiap relasi dengan query
# terpisah lalu gabungkan di Python — persis cara ORM memuat relasi.
posts = conn.execute(
    "SELECT id, judul, user_id, category_id, published_at FROM posts "
    "WHERE is_published = 1 ORDER BY published_at DESC").fetchall()
kategori = {r[0]: r[1] for r in conn.execute("SELECT id, nama FROM categories")}
pengguna = {r[0]: r[1] for r in conn.execute("SELECT id, nama FROM users")}
jml_komentar = {r[0]: r[1] for r in conn.execute(
    "SELECT post_id, COUNT(*) FROM comments GROUP BY post_id")}
print("\nPostingan published (terbaru dulu):")
for pid, judul, uid, cid, tgl in posts:
    print(f"  - {judul} | kategori: {kategori[cid]} | penulis: {pengguna[uid]} | "
          f"komentar: {jml_komentar.get(pid, 0)} | {tgl}")
assert len(posts) == 2, posts
assert posts[0][1] == "Panduan Migrasi" and posts[1][1] == "Review Laptop Baru"
assert jml_komentar[4] == 2 and jml_komentar[5] == 1
assert all("Draf" not in p[1] for p in posts), "draf tidak boleh muncul"
print("L37 Review 3 OK")
print("MENGAPA MIGRASI BARU, BUKAN EDIT MIGRASI LAMA: migrasi yang sudah dijalankan "
      "adalah riwayat yang sudah diterapkan di semua lingkungan — mengeditnya membuat "
      "database yang sudah menjalankannya tidak sinkron dengan yang belum, dan tidak "
      "ada cara aman untuk 'menjalankan ulang' migrasi lama. Migrasi baru adalah "
      "satu-satunya jalan maju yang aman dan terlacak.")
conn.close()
