"""472 r2: ETL inkremental upsert + karantina, idempoten 3x run (SQLite nyata)."""
import json, sqlite3, pathlib, tempfile, os
BARIS = [
    {"id_transaksi": "T1", "waktu": "2026-12-20T10:00:00", "status": "LUNAS", "nominal": 50000},
    {"id_transaksi": "T2", "waktu": "2026-12-20T10:05:00", "status": "pending", "nominal": 75000},
    {"id_transaksi": "T2", "waktu": "2026-12-20T11:00:00", "status": "Lunas", "nominal": 75000},
    {"id_transaksi": "T3", "waktu": "2026-12-20T10:10:00", "status": "lunas", "nominal": -1000},
    {"waktu": "2026-12-20T10:15:00", "status": "lunas", "nominal": 20000},
    {"id_transaksi": "T4", "waktu": "2026-12-20T10:20:00", "status": "PENDING", "nominal": 30000},
    {"id_transaksi": "T5", "waktu": "2026-12-20T10:25:00", "status": "lunas", "nominal": 45000},
    {"id_transaksi": "T6", "waktu": "2026-12-20T10:30:00", "status": "lunas", "nominal": 60000},
]
def etl(folder, baris):
    src = folder / "transaksi.jsonl"
    src.write_text("\n".join(json.dumps(b) for b in baris) + "\n")
    valid, karantina = {}, []
    terbaca = 0
    for line in src.read_text().splitlines():
        terbaca += 1
        try:
            b = json.loads(line)
        except json.JSONDecodeError:
            karantina.append({"baris": line, "alasan": "json rusak"}); continue
        if not b.get("id_transaksi"):
            karantina.append({**b, "alasan": "id_transaksi kosong"}); continue
        if not isinstance(b.get("nominal"), int) or b["nominal"] <= 0:
            karantina.append({**b, "alasan": "nominal bukan bulat positif"}); continue
        b["status"] = str(b["status"]).lower()
        lama = valid.get(b["id_transaksi"])
        if lama is None or b["waktu"] > lama["waktu"]:
            valid[b["id_transaksi"]] = b
    db = sqlite3.connect(folder / "etl.db")
    db.execute("CREATE TABLE IF NOT EXISTS transaksi (id_transaksi TEXT PRIMARY KEY, waktu TEXT, status TEXT, nominal INTEGER)")
    for b in valid.values():
        db.execute("""INSERT INTO transaksi VALUES (?,?,?,?)
          ON CONFLICT(id_transaksi) DO UPDATE SET waktu=excluded.waktu,
            status=excluded.status, nominal=excluded.nominal
          WHERE excluded.waktu > transaksi.waktu""",
          (b["id_transaksi"], b["waktu"], b["status"], b["nominal"]))
    db.commit()
    tmp = folder / "karantina.jsonl.tmp"
    tmp.write_text("\n".join(json.dumps(k, sort_keys=True) for k in karantina) + "\n")
    os.replace(tmp, folder / "karantina.jsonl")  # deterministik, tak berlipat
    ringkas = db.execute("SELECT COUNT(*), SUM(nominal) FROM transaksi").fetchone()
    db.close()
    print(f"terbaca={terbaca} valid={len(valid)} karantina={len(karantina)} dimuat={len(valid)} tabel={ringkas}")
    return ringkas, (folder / "karantina.jsonl").read_text()
with tempfile.TemporaryDirectory() as td:
    folder = pathlib.Path(td)
    hasil = [etl(folder, BARIS) for _ in range(3)]
    assert hasil[0] == hasil[1] == hasil[2], hasil
    assert hasil[0][0] == (5, 260000), hasil[0]  # T1,T2,T4,T5,T6
    # transaksi baru + update status id lama waktu lebih baru
    baris2 = BARIS + [
        {"id_transaksi": "T7", "waktu": "2026-12-20T12:00:00", "status": "lunas", "nominal": 10000},
        {"id_transaksi": "T4", "waktu": "2026-12-20T12:05:00", "status": "lunas", "nominal": 30000}]
    ringkas, _ = etl(folder, baris2)
    assert ringkas == (6, 270000), ringkas
    db = sqlite3.connect(folder / "etl.db")
    assert db.execute("SELECT status FROM transaksi WHERE id_transaksi='T4'").fetchone()[0] == "lunas"
print("3x run identik, karantina tak berlipat, update inkremental tepat")
print("472 r2 OK")
