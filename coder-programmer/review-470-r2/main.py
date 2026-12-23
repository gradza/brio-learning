"""470 r2: bug state lokal 2 instance vs penyimpanan bersama atomik (SQLite nyata)."""
import sqlite3, tempfile, pathlib
class Instance:
    def __init__(self): self.counter = 0
    def post_counter(self):
        self.counter += 1; return self.counter
a, b = Instance(), Instance()  # port 3001, 3002
sebelum = [(a if i % 2 == 0 else b).post_counter() for i in range(10)]
print("sebelum (lokal):", sebelum)
assert sebelum == [1,1,2,2,3,3,4,4,5,5]  # tidak naik 1..10: tiap instance hitung sendiri
with tempfile.TemporaryDirectory() as td:
    db = sqlite3.connect(pathlib.Path(td)/"shared.db")
    db.execute("CREATE TABLE counter (id INTEGER PRIMARY KEY, nilai INTEGER)")
    db.execute("INSERT INTO counter VALUES (1, 0)"); db.commit()
    def post_bersama():
        db.execute("UPDATE counter SET nilai = nilai + 1 WHERE id = 1"); db.commit()
        return db.execute("SELECT nilai FROM counter WHERE id=1").fetchone()[0]
    sesudah = [post_bersama() for _ in range(10)]  # dari instance mana pun
print("sesudah (bersama atomik):", sesudah)
assert sesudah == list(range(1, 11))
print("Kesimpulan: session->Redis/DB, cache->Redis, upload->object storage,")
print("rate-limit->Redis atomik; lokal hanya untuk data yang boleh hilang/beda per instance.")
print("470 r2 OK")
