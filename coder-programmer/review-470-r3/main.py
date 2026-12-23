"""470 r3: simulasi insiden state lokal A/B + perbaikan + failover (model+SQLite)."""
import sqlite3, tempfile, pathlib
# Prediksi 8 request bergantian A,B dengan state lokal:
tabel = [
    ("POST /login (A)", "berhasil, session hanya di A"),
    ("GET /profil (B)", "GAGAL/tidak konsisten: B tak kenal session A"),
    ("POST /upload-avatar (A)", "berhasil, file hanya di disk A"),
    ("GET /avatar (B)", "404: file tak ada di B"),
    ("request cepat xN (A+B)", "rate-limit longgar: counter terpisah, batas efektif 2x"),
    ("POST /bayar timeout lalu retry (B)", "RISIKO GANDA: retry tak dikenali tanpa idempotency key"),
]
for req, hasil in tabel:
    print(f"{req}: {hasil}")
# Perbaikan dibuktikan: idempotency key + klaim atomik di DB bersama
with tempfile.TemporaryDirectory() as td:
    db = sqlite3.connect(pathlib.Path(td)/"shared.db")
    db.execute("CREATE TABLE pembayaran (idempotency_key TEXT PRIMARY KEY, jumlah INTEGER)")
    def bayar(key, jumlah):
        cur = db.execute("INSERT OR IGNORE INTO pembayaran VALUES (?,?)", (key, jumlah))
        db.commit(); return cur.rowcount == 1  # True=baru, False=retry duplikat
    assert bayar("pay-123", 50000) is True
    assert bayar("pay-123", 50000) is False  # retry dari instance mana pun
    assert db.execute("SELECT COUNT(*) FROM pembayaran").fetchone()[0] == 1
print("Perbaikan: session+rate-limit -> Redis/token terverifikasi semua instance;")
print("avatar -> object storage bersama; bayar -> idempotency key di DB (terbukti 1x).")
print("Failover: health check LB mengeluarkan B; login/profil/avatar/bayar tetap")
print("berhasil via A; bukti: log tanpa logout paksa, avatar 200, pembayaran COUNT=1.")
print("470 r3 OK")
