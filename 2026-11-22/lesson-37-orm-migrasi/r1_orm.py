"""L37 — ORM dan Migrasi Database (Backend & API).
Latihan Space: model User dan Post dengan ORM, migrasi kedua tabel, seed 3 pengguna
masing-masing 1 postingan, query semua pengguna beserta postingannya.

Pendekatan: ORM mini di atas sqlite3 (Python stdlib) — memetakan tabel ke class
(User/Post), migrasi sebagai file SQL berversi, seed data, query relasi
(find_many(include_posts=True) ~ Prisma findMany({include:{posts:true}}).
Ini mendemonstrasikan konsep ORM (model->tabel, relasi, migrasi, seed) tanpa
instalasi Prisma yang berat; SQL dasar tetap terlihat eksplisit.
"""
import sqlite3
import os

DB = os.path.join(os.path.dirname(__file__), "r1_blog.db")
MIGRASI = os.path.join(os.path.dirname(__file__), "r1_migrasi_001.sql")

# --- Model: definisi tabel seperti schema ORM ---
class User:
    table = "users"
    def __init__(self, id, nama, email):
        self.id, self.nama, self.email = id, nama, email
    def __repr__(self):
        return f"User(id={self.id}, nama={self.nama!r}, email={self.email!r})"

class Post:
    table = "posts"
    def __init__(self, id, judul, user_id):
        self.id, self.judul, self.user_id = id, judul, user_id
    def __repr__(self):
        return f"Post(id={self.id}, judul={self.judul!r}, user_id={self.user_id})"

# --- Migrasi: jalankan file SQL berversi (seperti prisma migrate) ---
def migrate(conn):
    with open(MIGRASI, encoding="utf-8") as f:
        conn.executescript(f.read())
    conn.commit()
    print("Migrasi 001 diterapkan: tabel users + posts dibuat")

# --- Seed: isi data awal ---
def seed(conn):
    pengguna = [("Ani", "[EMAIL-REDACTED]"), ("Budi", "[EMAIL-REDACTED]"), ("Citra", "[EMAIL-REDACTED]")]
    cur = conn.cursor()
    for nama, email in pengguna:
        cur.execute("INSERT INTO users (nama, email) VALUES (?, ?)", (nama, email))
    judul = ["Halo dari Ani", "Catatan Budi", "Cerita Citra"]
    for user_id, j in enumerate(judul, start=1):
        cur.execute("INSERT INTO posts (judul, user_id) VALUES (?, ?)", (j, user_id))
    conn.commit()
    print("Seed: 3 pengguna, masing-masing 1 postingan")

# --- Query ala ORM: findMany({include: {posts: true}}) ---
def find_users_with_posts(conn):
    cur = conn.cursor()
    users = [User(*r) for r in cur.execute("SELECT id, nama, email FROM users ORDER BY id")]
    hasil = []
    for u in users:
        posts = [Post(*r) for r in cur.execute(
            "SELECT id, judul, user_id FROM posts WHERE user_id = ?", (u.id,))]
        hasil.append((u, posts))
    return hasil

if __name__ == "__main__":
    if os.path.exists(DB):
        os.remove(DB)  # mulai bersih seperti migrasi baru
    conn = sqlite3.connect(DB)
    migrate(conn)
    seed(conn)
    for user, posts in find_users_with_posts(conn):
        print(user, "->", posts)
    # Verifikasi
    cur = conn.cursor()
    assert cur.execute("SELECT COUNT(*) FROM users").fetchone()[0] == 3
    assert cur.execute("SELECT COUNT(*) FROM posts").fetchone()[0] == 3
    assert cur.execute("SELECT COUNT(*) FROM posts WHERE user_id = 2").fetchone()[0] == 1
    conn.close()
    print("L37 OK: model + migrasi + seed + query relasi lolos")
