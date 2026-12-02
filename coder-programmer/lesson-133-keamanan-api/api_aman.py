"""Demo perbaikan 3 lubang keamanan API (latihan L133).
1) Tanpa auth  -> decorator butuh token.
2) Query digabung dari string (SQL injection) -> query berparameter.
3) Error menampilkan detail DB -> pesan error umum.
Jalankan: python3 api_aman.py  (tes otomatis di bawah)
"""
import sqlite3

DB = sqlite3.connect(":memory:")
DB.execute("CREATE TABLE users (id INTEGER PRIMARY KEY, name TEXT, secret TEXT)")
DB.execute("INSERT INTO users VALUES (1, 'Ani', 'rahasia-ani')")
DB.execute("INSERT INTO users VALUES (2, 'Budi', 'rahasia-budi')")

VALID_TOKEN = {"user-1": 1, "user-2": 2}  # token -> user id

def butuh_auth(token):
    if token not in VALID_TOKEN:
        raise PermissionError("Unauthorized")
    return VALID_TOKEN[token]

def ambil_profil(token, user_id_diminta):
    """Broken access control diperbaiki: user hanya boleh ambil datanya sendiri."""
    pemilik = butuh_auth(token)
    if pemilik != user_id_diminta:
        raise PermissionError("Forbidden: bukan data Anda")
    cur = DB.execute("SELECT id, name FROM users WHERE id = ?", (user_id_diminta,))
    row = cur.fetchone()
    if row is None:
        raise LookupError("Data tidak ditemukan")  # pesan umum, tanpa detail DB
    return {"id": row[0], "name": row[1]}

def cari_nama_aman(nama):
    # Query berparameter: input "x' OR '1'='1" tidak lagi membocorkan semua baris.
    cur = DB.execute("SELECT id, name FROM users WHERE name = ?", (nama,))
    return cur.fetchall()

if __name__ == "__main__":
    # 1. Tanpa token -> ditolak
    try:
        ambil_profil(None, 1); print("GAGAL: tanpa token lolos")
    except PermissionError as e:
        print("OK tanpa token ditolak:", e)
    # 2. User 2 mencoba ambil data user 1 via ganti ID -> ditolak
    try:
        ambil_profil("user-2", 1); print("GAGAL: user lain bisa akses")
    except PermissionError as e:
        print("OK akses silang ditolak:", e)
    # 3. Pemilik sah bisa akses datanya
    print("OK pemilik sah:", ambil_profil("user-1", 1))
    # 4. Injection tidak mempan
    print("OK injection mengembalikan:", cari_nama_aman("x' OR '1'='1"))
    assert cari_nama_aman("x' OR '1'='1") == [], "injection harus kosong"
    print("Semua perbaikan terverifikasi.")
