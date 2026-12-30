"""520 r3 pipeline JSONL pemulihan crash: upsert idempoten + karantina + checkpoint sesudah commit."""
import hashlib, json

LINES = [
    '{"order_id":"A1","status":"pending","total":100000}',
    '{"order_id":"A2","status":"pending","total":50000}',
    '{"order_id":"A1","status":"pending","total":100000}',   # duplikat identik
    '{"order_id":"A1","status":"shipped","total":100000}',   # update status, bukan baris baru
    '{"order_id":"A3","status":"pending","total":-5}',       # rusak: total negatif
    '{"order_id":"","status":"pending","total":1000}',       # rusak: order_id kosong
    '{"order_id":"A4","status":"pending","total":25000}',
    'bukan json',                                            # rusak: parse
]

class Store:
    """Target + checkpoint; commit atomik simulasi: checkpoint hanya maju SETELAH commit."""
    def __init__(self): self.rows, self.checkpoint = {}, 0
    def commit_batch(self, rows, upto): self.rows, self.checkpoint = rows, upto
    def dump(self):
        return "\n".join(json.dumps(self.rows[k], sort_keys=True) for k in sorted(self.rows))
    def hash(self): return hashlib.sha256(self.dump().encode()).hexdigest()

def run(store, crash_mid_load=False):
    """Proses dari checkpoint; bila crash tengah Load sebelum checkpoint, tak ada yang ter-commit."""
    rep = {"baru": 0, "diperbarui": 0, "dilewati": 0, "karantina": []}
    work = {k: dict(v) for k, v in store.rows.items()}  # staging, belum commit
    lines = LINES[store.checkpoint:]
    for i, raw in enumerate(lines):
        if crash_mid_load and i == 3:
            raise RuntimeError("crash tengah Load sebelum checkpoint")
        try: rec = json.loads(raw)
        except Exception: rep["karantina"].append((raw, "json tidak valid")); continue
        oid, total = rec.get("order_id"), rec.get("total")
        if not oid: rep["karantina"].append((raw, "order_id kosong")); continue
        if not isinstance(total, (int, float)) or total < 0:
            rep["karantina"].append((raw, "total negatif/tidak valid")); continue
        if oid not in work: work[oid] = rec; rep["baru"] += 1
        elif work[oid] == rec: rep["dilewati"] += 1          # duplikat identik
        else: work[oid] = rec; rep["diperbarui"] += 1        # upsert kunci alami
    store.commit_batch(work, len(LINES))  # checkpoint sesudah commit
    return rep

store = Store()
# 1) crash: tidak ada commit, checkpoint tetap 0
try: run(store, crash_mid_load=True); assert False
except RuntimeError: pass
assert store.rows == {} and store.checkpoint == 0
# 2) pemulihan normal
r1 = run(store)
assert (r1["baru"], r1["diperbarui"], r1["dilewati"], len(r1["karantina"])) == (3, 1, 1, 3), r1
assert len(store.rows) == 3 and store.rows["A1"]["status"] == "shipped"
total = sum(r["total"] for r in store.rows.values()); assert total == 175000, total
h1, dump1 = store.hash(), store.dump()
# 3) normal lagi input sama (replay dari awal, checkpoint di-reset simulasi rerun penuh)
store2 = Store(); store2.rows = {k: dict(v) for k, v in store.rows.items()}
r2 = run(store2)  # checkpoint 0 -> proses ulang semua: harus idempoten
assert len(store2.rows) == 3 and sum(r["total"] for r in store2.rows.values()) == 175000
assert store2.hash() == h1 and store2.dump() == dump1, "hash dua run normal terakhir harus sama"
# A1 pending di replay akan menimpa shipped lalu shipped lagi -> akhir tetap shipped (urutan sama)
assert store2.rows["A1"]["status"] == "shipped"
print(f"520 PASS: crash tanpa commit (checkpoint 0); pemulihan baru={r1['baru']} diperbarui={r1['diperbarui']} dilewati={r1['dilewati']} karantina={len(r1['karantina'])} {[a for _,a in r1['karantina']]}; baris akhir=3 total=175000 hash sama={h1[:16]}...")
