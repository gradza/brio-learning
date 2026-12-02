"""L42 Review 2 — "aplikasi" Daftar Tugas Offline (sqlite3).
Skema sama dengan review2_main.dart (sqflite): tugas(id, judul, tanggal, selesai).
Dipanggil sebagai proses terpisah oleh review2_bukti.py untuk membuktikan
persistensi lintas sesi (mode pesawat + force-close + buka lagi).
"""
import json
import os
import sqlite3
import sys

DB = os.path.join(os.path.dirname(__file__), "r2_tugas.db")

def koneksi():
    conn = sqlite3.connect(DB)
    conn.execute(
        "CREATE TABLE IF NOT EXISTS tugas ("
        "id INTEGER PRIMARY KEY AUTOINCREMENT, judul TEXT NOT NULL, "
        "tanggal TEXT NOT NULL, selesai INTEGER NOT NULL DEFAULT 0)"
    )
    return conn

def main():
    cmd = sys.argv[1]
    conn = koneksi()
    if cmd == "tambah":
        conn.execute("INSERT INTO tugas (judul, tanggal) VALUES (?, ?)",
                     (sys.argv[2], sys.argv[3]))
        conn.commit()
        print("ditambah:", sys.argv[2])
    elif cmd == "daftar":
        rows = conn.execute("SELECT id, judul, tanggal, selesai FROM tugas ORDER BY tanggal").fetchall()
        print(json.dumps(rows, ensure_ascii=False))
    elif cmd == "toggle":
        conn.execute("UPDATE tugas SET selesai = 1 - selesai WHERE id = ?", (sys.argv[2],))
        conn.commit()
        print("toggle id:", sys.argv[2])
    elif cmd == "ubah":
        conn.execute("UPDATE tugas SET judul = ? WHERE id = ?", (sys.argv[3], sys.argv[2]))
        conn.commit()
        print("ubah id:", sys.argv[2], "->", sys.argv[3])
    elif cmd == "hapus":
        conn.execute("DELETE FROM tugas WHERE id = ?", (sys.argv[2],))
        conn.commit()
        print("hapus id:", sys.argv[2])
    elif cmd == "cari":
        rows = conn.execute(
            "SELECT id, judul, tanggal, selesai FROM tugas WHERE judul LIKE ? ORDER BY tanggal",
            (f"%{sys.argv[2]}%",)).fetchall()
        print(json.dumps(rows, ensure_ascii=False))
    conn.close()

if __name__ == "__main__":
    main()
