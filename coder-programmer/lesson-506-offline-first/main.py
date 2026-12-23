"""506: skema notes+outbox sqlite nyata, 3 skenario sinkronisasi."""
import pathlib, sqlite3
HERE = pathlib.Path(__file__).parent
db = sqlite3.connect(":memory:")
db.executescript("""
CREATE TABLE notes(id TEXT PRIMARY KEY, judul TEXT, versi INTEGER);
CREATE TABLE outbox(id INTEGER PRIMARY KEY, operasi TEXT, entity_id TEXT,
  payload TEXT, idempotency_key TEXT UNIQUE, status TEXT);
""")
server = {}   # entity_id -> (judul, versi); kunci idempotency yang sudah diproses
diproses = set()
def buat_offline(id_, judul):
    db.execute("INSERT INTO notes VALUES(?,?,0)", (id_, judul))
    db.execute("INSERT INTO outbox(operasi,entity_id,payload,idempotency_key,status)"
               " VALUES('create',?,?,?,'pending')", (id_, judul, f"{id_}-create"))
def sinkron(timeout_sekali=False):
    hasil = []
    for oid, op, eid, payload, kunci in db.execute(
            "SELECT id,operasi,entity_id,payload,idempotency_key FROM outbox WHERE status='pending'"):
        if kunci in diproses:
            hasil.append((eid, "duplikat-dikenali"))
        elif eid in server and op == "create":
            hasil.append((eid, "konflik-versi-server"))
            db.execute("UPDATE outbox SET status='konflik' WHERE id=?", (oid,)); continue
        else:
            server[eid] = (payload, 1); diproses.add(kunci)
            hasil.append((eid, "timeout-setelah-simpan" if timeout_sekali else "ack"))
            if timeout_sekali:
                continue    # ack hilang: outbox tetap pending, akan dikirim ulang
        db.execute("UPDATE outbox SET status='selesai' WHERE id=?", (oid,))
    return hasil

# Skenario 1: buat catatan offline
buat_offline("n1", "belanja")
print("offline:", list(db.execute("SELECT * FROM notes")), list(db.execute("SELECT entity_id,status FROM outbox")))
# Skenario 2: timeout setelah server menyimpan -> kirim ulang kunci sama
print("sinkron timeout:", sinkron(timeout_sekali=True), "server:", server)
print("kirim ulang    :", sinkron(), "server tetap satu:", len(server) == 1)
assert len(server) == 1
# Skenario 3: konflik dua perangkat - server sudah punya n2 versi lain
server["n2"] = ("dari perangkat lain", 3)
buat_offline("n2", "versi saya")
print("konflik:", sinkron(), "server n2 tidak tertimpa:", server["n2"])
assert server["n2"] == ("dari perangkat lain", 3)
(HERE/"skema.sql").write_text(
 "CREATE TABLE notes(id TEXT PRIMARY KEY, judul TEXT, versi INTEGER);\n"
 "CREATE TABLE outbox(id INTEGER PRIMARY KEY, operasi TEXT, entity_id TEXT,\n"
 "  payload TEXT, idempotency_key TEXT UNIQUE, status TEXT);\n")
print("506 OK")
