# Klasifikasi: a unit, b integrasi DB nyata, c E2E, d integrasi mock gateway,
# e unit, f integrasi/contract. E2E blocking maks 2: c + login-checkout.
# Contoh level rendah: total kupon kedaluwarsa (unit) + transaksi stok (integrasi).
import sqlite3
KLASIFIKASI = {"a": "unit", "b": "integrasi", "c": "e2e", "d": "integrasi", "e": "unit", "f": "integrasi"}
assert list(KLASIFIKASI.values()).count("e2e") == 1

def total(subtotal, kupon_persen, kupon_berlaku, pajak_persen=0.11, ongkir=15000):
    diskon = subtotal * kupon_persen if kupon_berlaku else 0
    dasar = subtotal - diskon
    return dasar + dasar * pajak_persen + ongkir

assert abs(total(100000, 0.10, True) - (90000 * 1.11 + 15000)) < 1e-9
assert abs(total(100000, 0.10, False) - (100000 * 1.11 + 15000)) < 1e-9, "kupon kedaluwarsa tanpa diskon"

db = sqlite3.connect(":memory:")
db.execute("CREATE TABLE stok(sku TEXT PRIMARY KEY, jumlah INTEGER)")
db.execute("CREATE TABLE pesanan(id INTEGER PRIMARY KEY, sku TEXT, qty INTEGER)")
db.execute("INSERT INTO stok VALUES('A', 1)"); db.commit()
def buat_pesanan(sku, qty):
    try:
        db.execute("BEGIN")
        stok = db.execute("SELECT jumlah FROM stok WHERE sku=?", (sku,)).fetchone()[0]
        if stok < qty: raise ValueError("stok habis")
        db.execute("UPDATE stok SET jumlah=jumlah-? WHERE sku=?", (qty, sku))
        db.execute("INSERT INTO pesanan(sku,qty) VALUES(?,?)", (sku, qty))
        db.commit(); return True
    except ValueError:
        db.rollback(); return False

assert buat_pesanan("A", 1) and not buat_pesanan("A", 1)
assert db.execute("SELECT COUNT(*) FROM pesanan").fetchone()[0] == 1, "gagal tidak tersimpan"
print("560-r3 PASS klasifikasi + unit kupon + integrasi transaksi")
