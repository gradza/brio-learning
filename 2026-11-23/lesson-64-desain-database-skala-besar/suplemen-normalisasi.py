"""SUPLEMEN KOORDINATOR — L64 Normalisasi (gap: studi agen membahas partisi/sharding/
replika, tetapi tidak normalisasi, padahal materi pelajaran membukanya dengan
"Normalisasi membantu menghindari duplikasi").
Demo sqlite3 (stdlib): tabel tak-ternormalisasi dengan duplikasi nama/email
pelanggan -> dekomposisi ke 3NF (pelanggan + pesanan via FK) -> bukti:
nama pelanggan tersimpan 1x, anomali update hilang, JOIN mengembalikan data sama.
Dijalankan: python3 suplemen-normalisasi.py
"""
import sqlite3


def main():
    con = sqlite3.connect(":memory:")
    cur = con.cursor()

    # 1. Tak-ternormalisasi: nama+email pelanggan disalin di tiap pesanan.
    cur.execute(
        "CREATE TABLE pesanan_mentah (id INTEGER, pelanggan_nama TEXT,"
        " pelanggan_email TEXT, produk TEXT, harga INTEGER)"
    )
    mentah = [
        (1, "Ayu", "[EMAIL-REDACTED]", "Kopi", 20000),
        (2, "Ayu", "[EMAIL-REDACTED]", "Teh", 15000),
        (3, "Ayu", "[EMAIL-REDACTED]", "Roti", 12000),
        (4, "Budi", "[EMAIL-REDACTED]", "Kopi", 20000),
    ]
    cur.executemany("INSERT INTO pesanan_mentah VALUES (?,?,?,?,?)", mentah)
    cur.execute("SELECT COUNT(*) FROM pesanan_mentah WHERE pelanggan_nama='Ayu'")
    assert cur.fetchone()[0] == 3
    cur.execute("SELECT COUNT(DISTINCT pelanggan_email) FROM pesanan_mentah")
    assert cur.fetchone()[0] == 2
    print("PASS tak-ternormalisasi: nama 'Ayu' tersimpan 3x (duplikasi), 2 email unik")

    # Anomali update: ganti email Ayu -> harus ubah 3 baris, rawan 1 terlewat.
    cur.execute("UPDATE pesanan_mentah SET pelanggan_email='[EMAIL-REDACTED]' WHERE id=1")
    cur.execute(
        "SELECT COUNT(DISTINCT pelanggan_email) FROM pesanan_mentah"
        " WHERE pelanggan_nama='Ayu'"
    )
    assert cur.fetchone()[0] == 2, "Ayu kini punya 2 email berbeda = inkonsisten"
    print("PASS anomali update terbukti: 1 baris diubah, Ayu kini punya 2 email")

    # 2. Normalisasi ke 3NF: pelanggan sekali, pesanan hanya menyimpan FK.
    cur.execute(
        "CREATE TABLE pelanggan (id INTEGER PRIMARY KEY, nama TEXT, email TEXT)"
    )
    cur.execute(
        "CREATE TABLE pesanan (id INTEGER PRIMARY KEY, pelanggan_id INTEGER,"
        " produk TEXT, harga INTEGER, FOREIGN KEY(pelanggan_id) REFERENCES pelanggan(id))"
    )
    cur.executemany(
        "INSERT INTO pelanggan VALUES (?,?,?)",
        [(1, "Ayu", "[EMAIL-REDACTED]"), (2, "Budi", "[EMAIL-REDACTED]")],
    )
    cur.executemany(
        "INSERT INTO pesanan VALUES (?,?,?,?)",
        [(1, 1, "Kopi", 20000), (2, 1, "Teh", 15000),
         (3, 1, "Roti", 12000), (4, 2, "Kopi", 20000)],
    )
    cur.execute("SELECT COUNT(*) FROM pelanggan WHERE nama='Ayu'")
    assert cur.fetchone()[0] == 1
    print("PASS 3NF: nama 'Ayu' tersimpan 1x di tabel pelanggan")

    # Update email kini 1 baris, semua pesanan ikut konsisten.
    cur.execute("UPDATE pelanggan SET email='[EMAIL-REDACTED]' WHERE id=1")
    cur.execute(
        "SELECT COUNT(DISTINCT p.email) FROM pesanan o"
        " JOIN pelanggan p ON p.id=o.pelanggan_id WHERE p.nama='Ayu'"
    )
    assert cur.fetchone()[0] == 1
    print("PASS update 1 baris -> semua pesanan Ayu konsisten (email baru)")

    # JOIN mengembalikan data yang sama seperti tabel mentah (4 pesanan).
    cur.execute(
        "SELECT o.id, p.nama, p.email, o.produk, o.harga FROM pesanan o"
        " JOIN pelanggan p ON p.id=o.pelanggan_id ORDER BY o.id"
    )
    rows = cur.fetchall()
    assert len(rows) == 4 and rows[0] == (1, "Ayu", "[EMAIL-REDACTED]", "Kopi", 20000)
    print("PASS JOIN 3NF mengembalikan 4 pesanan yang sama (data tidak hilang)")

    print("SEMUA SUPLEMEN L64 PASS")


if __name__ == "__main__":
    main()
