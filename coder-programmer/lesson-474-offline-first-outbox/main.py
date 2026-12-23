"""474 Offline-first outbox: sqlite lokal, sync mock server idempoten by id."""
import sqlite3, uuid
from pathlib import Path
db_path = Path(__file__).parent / "catatan.db"
if db_path.exists():
    db_path.unlink()
db = sqlite3.connect(db_path)
db.execute("CREATE TABLE catatan (id TEXT PRIMARY KEY, isi TEXT, status TEXT, updated TEXT)")

def buat_offline(isi):
    cid = str(uuid.uuid5(uuid.NAMESPACE_URL, "catatan:" + isi))  # id stabil dari klien
    db.execute("INSERT OR IGNORE INTO catatan VALUES (?,?,?,datetime('now'))",
               (cid, isi, "pending"))
    db.commit()
    return cid

server = {}  # mock server: idempoten by id (upsert)
def sync():
    terkirim = 0
    for cid, isi in db.execute("SELECT id, isi FROM catatan WHERE status='pending'"):
        server[cid] = isi          # retry upsert id sama -> tidak duplikat
        db.execute("UPDATE catatan SET status='synced' WHERE id=?", (cid,))
        terkirim += 1
    db.commit()
    return terkirim

id1 = buat_offline("belanja kopi")       # dibuat saat offline
id2 = buat_offline("rapat jam 10")
assert db.execute("SELECT COUNT(*) FROM catatan WHERE status='pending'").fetchone()[0] == 2
assert sync() == 2 and len(server) == 2
# Retry: tandai pending lagi (seolah respons hilang) lalu sync ulang
db.execute("UPDATE catatan SET status='pending'"); db.commit()
assert sync() == 2 and len(server) == 2, "retry tidak boleh menduplikat di server"
assert server[id1] == "belanja kopi" and server[id2] == "rapat jam 10"
assert db.execute("SELECT COUNT(*) FROM catatan WHERE status='synced'").fetchone()[0] == 2
db.close()
print("OK 474: offline -> outbox pending -> sync idempoten, retry tanpa duplikat")
