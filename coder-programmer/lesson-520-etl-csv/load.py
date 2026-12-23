# Tahap 3 ETL: LOAD — upsert ke SQLite berdasarkan primary key `id`,
# sehingga menjalankan pipeline dua kali TIDAK menggandakan baris
# (idempotent). Karantina ditulis ulang (mode "w"), bukan ditambah.
import csv
import sqlite3


def load(clean, quarantine, db_path, quarantine_path):
    conn = sqlite3.connect(db_path)
    try:
        conn.execute(
            "CREATE TABLE IF NOT EXISTS penjualan ("
            "id INTEGER PRIMARY KEY, tanggal TEXT, produk TEXT, "
            "jumlah INTEGER, harga_satuan INTEGER, total INTEGER, "
            "email_pembeli TEXT)")
        conn.executemany(
            "INSERT INTO penjualan VALUES (:id,:tanggal,:produk,:jumlah,"
            ":harga_satuan,:total,:email_pembeli) "
            "ON CONFLICT(id) DO UPDATE SET tanggal=excluded.tanggal, "
            "produk=excluded.produk, jumlah=excluded.jumlah, "
            "harga_satuan=excluded.harga_satuan, total=excluded.total, "
            "email_pembeli=excluded.email_pembeli",
            clean)
        conn.commit()
        total_rows = conn.execute("SELECT COUNT(*) FROM penjualan").fetchone()[0]
        grand_total = conn.execute(
            "SELECT COALESCE(SUM(total),0) FROM penjualan").fetchone()[0]
    finally:
        conn.close()

    fields = ["id", "tanggal", "produk", "jumlah", "harga_satuan",
              "email_pembeli", "alasan"]
    with open(quarantine_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        for row in quarantine:
            writer.writerow({k: row.get(k, "") for k in fields})
    return total_rows, grand_total
