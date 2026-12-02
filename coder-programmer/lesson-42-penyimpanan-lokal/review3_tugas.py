"""L42 Review 3 — "aplikasi" Daftar Tugas Offline v2 (sqlite3 + JSON prefs).
Tugas: judul, deskripsi, deadline, selesai. Preferensi (prefs.json, setara
SharedPreferences): nama pengguna + pilihan urutan terakhir SAJA.
Dipanggil sebagai proses terpisah oleh review3_bukti.py.
"""
import json
import os
import sqlite3
import sys

DIR = os.path.dirname(__file__)
DB = os.path.join(DIR, "r3_tugas.db")
PREFS = os.path.join(DIR, "r3_prefs.json")

def koneksi():
    conn = sqlite3.connect(DB)
    conn.execute(
        "CREATE TABLE IF NOT EXISTS tugas ("
        "id INTEGER PRIMARY KEY AUTOINCREMENT, judul TEXT NOT NULL, "
        "deskripsi TEXT NOT NULL, deadline TEXT NOT NULL, "
        "selesai INTEGER NOT NULL DEFAULT 0)"
    )
    return conn

def baca_prefs():
    if os.path.exists(PREFS):
        with open(PREFS) as f:
            return json.load(f)
    return {}

def simpan_prefs(p):
    with open(PREFS, "w") as f:
        json.dump(p, f)

def main():
    cmd = sys.argv[1]
    if cmd == "set-nama":
        p = baca_prefs(); p["nama_pengguna"] = sys.argv[2]; simpan_prefs(p)
        print("nama_pengguna:", sys.argv[2])
        return
    if cmd == "set-urut":
        p = baca_prefs(); p["urutan_terakhir"] = sys.argv[2]; simpan_prefs(p)
        print("urutan_terakhir:", sys.argv[2])
        return
    if cmd == "prefs":
        print(json.dumps(baca_prefs(), ensure_ascii=False))
        return
    conn = koneksi()
    if cmd == "tambah":
        conn.execute("INSERT INTO tugas (judul, deskripsi, deadline) VALUES (?, ?, ?)",
                     (sys.argv[2], sys.argv[3], sys.argv[4]))
        conn.commit()
        print("ditambah:", sys.argv[2])
    elif cmd == "daftar":
        urut = sys.argv[2] if len(sys.argv) > 2 else "deadline"
        kolom = "deadline" if urut == "deadline" else "judul"
        rows = conn.execute(
            f"SELECT id, judul, deskripsi, deadline, selesai FROM tugas ORDER BY {kolom}").fetchall()
        print(json.dumps(rows, ensure_ascii=False))
    elif cmd == "selesai":
        conn.execute("UPDATE tugas SET selesai = 1 WHERE id = ?", (sys.argv[2],))
        conn.commit()
        print("selesai id:", sys.argv[2])
    elif cmd == "hapus":
        conn.execute("DELETE FROM tugas WHERE id = ?", (sys.argv[2],))
        conn.commit()
        print("hapus id:", sys.argv[2])
    elif cmd == "cari":
        rows = conn.execute(
            "SELECT id, judul, deskripsi, deadline, selesai FROM tugas "
            "WHERE judul LIKE ? OR deskripsi LIKE ? ORDER BY deadline",
            (f"%{sys.argv[2]}%", f"%{sys.argv[2]}%")).fetchall()
        print(json.dumps(rows, ensure_ascii=False))
    conn.close()

if __name__ == "__main__":
    main()
