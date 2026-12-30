# Unit: diskon bertingkat edge. Integrasi: checkout+DB sqlite, pembayaran mock.
# E2E happy path disimulasikan sebagai alur fungsi (browser absen, dicatat jujur).
import sqlite3

def diskon(subtotal):
    if subtotal >= 500_000: return subtotal * 0.10
    if subtotal >= 200_000: return subtotal * 0.05
    return 0

def ongkir(subtotal_setelah_diskon):
    return 0 if subtotal_setelah_diskon >= 300_000 else 15_000

# unit edge tepat batas
assert diskon(199_999) == 0 and diskon(200_000) == 10_000
assert diskon(500_000) == 50_000 and ongkir(300_000) == 0 and ongkir(299_999) == 15_000

db = sqlite3.connect(":memory:")
db.execute("CREATE TABLE stok(sku TEXT PRIMARY KEY, jumlah INTEGER)")
db.execute("INSERT INTO stok VALUES('A', 2)"); db.commit()

def checkout(sku, qty, bayar):  # bayar = mock layanan eksternal -> bool
    stok = db.execute("SELECT jumlah FROM stok WHERE sku=?", (sku,)).fetchone()[0]
    if stok < qty: return "stok habis"
    if not bayar(): return "pembayaran ditolak"  # stok tidak berkurang
    db.execute("UPDATE stok SET jumlah=jumlah-? WHERE sku=?", (qty, sku)); db.commit()
    return "konfirmasi"

assert checkout("A", 1, lambda: False) == "pembayaran ditolak"
assert db.execute("SELECT jumlah FROM stok").fetchone()[0] == 2
assert checkout("A", 1, lambda: True) == "konfirmasi"
assert db.execute("SELECT jumlah FROM stok").fetchone()[0] == 1
assert checkout("A", 5, lambda: True) == "stok habis"
print("560-r2 PASS unit+integrasi mock; e2e browser tidak dijalankan")
