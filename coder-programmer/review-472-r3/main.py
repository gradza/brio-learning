"""472 r3: ETL pesanan idempoten upsert + karantina ditimpa (SQLite nyata)."""
import json, sqlite3, pathlib, tempfile
BARIS = [
    {"order_id": "O1", "status": "PENDING", "total": 100000, "updated_at": "2026-12-20T09:00:00"},
    {"order_id": "O1", "status": "Lunas", "total": 100000, "updated_at": "2026-12-20T10:00:00"},
    {"order_id": "O2", "status": "lunas", "total": 50000, "updated_at": "2026-12-20T09:05:00"},
    {"order_id": "O2", "status": "lunas", "total": 50000, "updated_at": "2026-12-20T09:05:00"},
    {"order_id": "O3", "status": "lunas", "total": -5000, "updated_at": "2026-12-20T09:10:00"},
    {"status": "lunas", "total": 20000, "updated_at": "2026-12-20T09:15:00"},
    {"order_id": "O4", "status": "PENDING", "total": 75000, "updated_at": "2026-12-20T09:20:00"},
    {"order_id": "O5", "status": "lunas", "total": 0, "updated_at": "2026-12-20T09:25:00"},
]
def etl(folder, baris):
    src = folder / "pesanan_masuk.jsonl"
    src.write_text("\n".join(json.dumps(b) for b in baris) + "\n")
    valid, karantina = {}, []
    for no, line in enumerate(src.read_text().splitlines(), 1):
        b = json.loads(line)
        if not b.get("order_id"):
            karantina.append({"baris": no, "alasan": "order_id kosong", "data": b}); continue
        if b.get("total", -1) < 0:
            karantina.append({"baris": no, "alasan": "total negatif", "data": b}); continue
        b["status"] = str(b["status"]).lower()
        lama = valid.get(b["order_id"])
        if lama is None or b["updated_at"] > lama["updated_at"]:
            valid[b["order_id"]] = b
    db = sqlite3.connect(folder / "pesanan.db")
    db.execute("CREATE TABLE IF NOT EXISTS pesanan (order_id TEXT PRIMARY KEY, status TEXT, total INTEGER, updated_at TEXT)")
    for b in valid.values():
        db.execute("""INSERT INTO pesanan VALUES (?,?,?,?)
          ON CONFLICT(order_id) DO UPDATE SET status=excluded.status,
            total=excluded.total, updated_at=excluded.updated_at
          WHERE excluded.updated_at > pesanan.updated_at""",
          (b["order_id"], b["status"], b["total"], b["updated_at"]))
    db.commit()
    (folder / "karantina.jsonl").write_text(  # ditimpa, bukan append
        "\n".join(json.dumps(k, sort_keys=True) for k in karantina) + "\n")
    ringkas = db.execute("SELECT COUNT(*), SUM(total) FROM pesanan").fetchone()
    db.close()
    print(f"dibaca={len(baris)} valid={len(valid)} ditolak={len(karantina)} dimuat={len(valid)} tabel={ringkas}")
    return ringkas
with tempfile.TemporaryDirectory() as td:
    folder = pathlib.Path(td)
    hasil = [etl(folder, BARIS) for _ in range(3)]
    assert hasil[0] == hasil[1] == hasil[2] == (4, 225000), hasil
    baris2 = BARIS + [{"order_id": "O4", "status": "LUNAS", "total": 75000,
                       "updated_at": "2026-12-20T12:00:00"}]
    assert etl(folder, baris2) == (4, 225000)  # baris tetap, status berubah
    db = sqlite3.connect(folder / "pesanan.db")
    assert db.execute("SELECT status FROM pesanan WHERE order_id='O4'").fetchone()[0] == "lunas"
print("3x identik, update status tanpa duplikat")
print("472 r3 OK")
