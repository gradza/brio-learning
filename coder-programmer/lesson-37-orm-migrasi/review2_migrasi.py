"""L37 Review 2 — Migrasi 002: bio + is_active di users, tabel Comment,
tabel Category + relasi many-to-many Post-Category.
Alur: buat DB baru -> terapkan migrasi 001 -> terapkan 002 -> UJI rollback 002
(drop tabel baru + drop kolom) -> terapkan ulang 002 -> seed -> query ORM.
"""
import os
import sqlite3

DB = os.path.join(os.path.dirname(__file__), "r2_blog.db")
if os.path.exists(DB):
    os.remove(DB)

MIGRASI_001 = """
CREATE TABLE users (id INTEGER PRIMARY KEY, nama TEXT, email TEXT);
CREATE TABLE posts (id INTEGER PRIMARY KEY, user_id INTEGER, judul TEXT, isi TEXT,
    FOREIGN KEY (user_id) REFERENCES users(id));
"""
MIGRASI_002 = """
ALTER TABLE users ADD COLUMN bio TEXT;
ALTER TABLE users ADD COLUMN is_active INTEGER NOT NULL DEFAULT 1;
CREATE TABLE comments (id INTEGER PRIMARY KEY, post_id INTEGER, user_id INTEGER,
    isi TEXT, created_at TEXT DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (post_id) REFERENCES posts(id), FOREIGN KEY (user_id) REFERENCES users(id));
CREATE TABLE categories (id INTEGER PRIMARY KEY, nama TEXT UNIQUE);
CREATE TABLE post_categories (post_id INTEGER, category_id INTEGER,
    PRIMARY KEY (post_id, category_id),
    FOREIGN KEY (post_id) REFERENCES posts(id), FOREIGN KEY (category_id) REFERENCES categories(id));
"""
ROLLBACK_002 = """
DROP TABLE post_categories;
DROP TABLE categories;
DROP TABLE comments;
ALTER TABLE users DROP COLUMN bio;
ALTER TABLE users DROP COLUMN is_active;
"""

def kolom_tabel(conn, tabel):
    return [r[1] for r in conn.execute(f"PRAGMA table_info({tabel})")]

def terapkan_002(conn):
    conn.executescript(MIGRASI_002)
    conn.commit()

conn = sqlite3.connect(DB)
conn.execute("PRAGMA foreign_keys = ON")
conn.executescript(MIGRASI_001)
conn.commit()
print("Migrasi 001 OK:", [r[0] for r in conn.execute("SELECT name FROM sqlite_master WHERE type='table'")])

terapkan_002(conn)
assert "bio" in kolom_tabel(conn, "users") and "is_active" in kolom_tabel(conn, "users")
assert conn.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='comments'").fetchone()
assert conn.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='post_categories'").fetchone()
print("Migrasi 002 OK: bio/is_active ada, comments + categories + post_categories ada")

# UJI ROLLBACK: kembali ke keadaan 001, lalu migrasi ulang (bukti migrasi bisa diulang)
conn.executescript(ROLLBACK_002)
conn.commit()
assert "bio" not in kolom_tabel(conn, "users") and "is_active" not in kolom_tabel(conn, "users")
assert conn.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='comments'").fetchone() is None
print("Rollback 002 OK: kolom & tabel baru hilang, skema kembali ke 001")
terapkan_002(conn)
print("Re-migrasi 002 OK")

# Seed: 2 pengguna aktif + 1 non-aktif; 2 postingan aktif x 2 komentar + 1-2 kategori
conn.executemany("INSERT INTO users (nama, email, bio, is_active) VALUES (?, ?, ?, ?)", [
    ("Ani", "[EMAIL-REDACTED]", "Penulis teknologi", 1),
    ("Budi", "[EMAIL-REDACTED]", "Pembaca setia", 1),
    ("Citra", "[EMAIL-REDACTED]", "Akun lama", 0),  # non-aktif
])
conn.executemany("INSERT INTO posts (user_id, judul, isi) VALUES (?, ?, ?)", [
    (1, "Belajar ORM", "ORM memudahkan akses database."),
    (2, "Migrasi Itu Penting", "Migrasi membuat skema bisa dilacak."),
    (3, "Postingan Akun Nonaktif", "Tidak boleh muncul di query."),
])
conn.executemany("INSERT INTO categories (nama) VALUES (?)", [("Teknologi",), ("Tutorial",)])
conn.executemany("INSERT INTO post_categories VALUES (?, ?)", [(1, 1), (1, 2), (2, 1)])
conn.executemany("INSERT INTO comments (post_id, user_id, isi) VALUES (?, ?, ?)", [
    (1, 2, "Setuju, ORM sangat membantu!"),
    (1, 1, "Terima kasih sudah membaca."),
    (2, 1, "Contoh migrasi yang rapi."),
    (2, 2, "Rollback-nya juga diuji, bagus."),
    (3, 1, "Komentar di postingan nonaktif."),
])
conn.commit()

# Satu query ORM-style: postingan + penulis + kategori + jumlah komentar,
# hanya dari pengguna AKTIF.
# PELAJARAN PENTING: menggabungkan DUA relasi one-to-many (komentar + kategori)
# dalam satu query membuat perkalian kartesian — GROUP_CONCAT berduplikat dan
# COUNT membengkak (2 komentar x 2 kategori = 4). Solusi: COUNT(DISTINCT ...) dan
# GROUP_CONCAT(DISTINCT ...) — atau pisahkan jadi dua query seperti ORM sungguhan.
rows = conn.execute("""
SELECT p.id, p.judul, u.nama, GROUP_CONCAT(DISTINCT c.nama) AS kategori,
       COUNT(DISTINCT cm.id) AS jumlah_komentar
FROM posts p
JOIN users u ON u.id = p.user_id
LEFT JOIN post_categories pc ON pc.post_id = p.id
LEFT JOIN categories c ON c.id = pc.category_id
LEFT JOIN comments cm ON cm.post_id = p.id
WHERE u.is_active = 1
GROUP BY p.id ORDER BY p.id
""").fetchall()
for r in rows:
    print(r)
assert len(rows) == 2, rows
assert rows[0][:3] == (1, "Belajar ORM", "Ani"), rows[0]
assert set(rows[0][3].split(",")) == {"Teknologi", "Tutorial"}, rows[0]
assert rows[0][4] == 2, rows[0]
assert rows[1][:3] == (2, "Migrasi Itu Penting", "Budi"), rows[1]
assert set(rows[1][3].split(",")) == {"Teknologi"}, rows[1]
assert rows[1][4] == 2, rows[1]
print("L37 Review 2 OK")
conn.close()
