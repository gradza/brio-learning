# Draft offline: SQLite drafts, SharedPreferences=JSON file, Secure Storage=stub
# terpisah (token tidak dicetak utuh). Logout: token+nama dihapus, urutan+draf
# dipertahankan. Alasan privasi: draf milik perangkat bersama bisa dibaca user
# berikut -> di produk nyata tawarkan hapus; di latihan dipertahankan demi UX
# (tidak kehilangan tulisan), token/nama wajib hilang.
import json, os, sqlite3, tempfile
d = tempfile.mkdtemp()
db = sqlite3.connect(os.path.join(d, "app.db"))
db.execute("CREATE TABLE drafts(id INTEGER PRIMARY KEY, judul TEXT, isi TEXT, updated_at TEXT)")
for j, t in [("A", "2026-12-29T10:00"), ("B", "2026-12-29T11:00")]:
    db.execute("INSERT INTO drafts(judul,isi,updated_at) VALUES(?,?,?)", (j, "isi " + j, t))
db.commit()
prefs_path = os.path.join(d, "prefs.json"); secure_path = os.path.join(d, "secure.json")
json.dump({"nama": "Brio", "urutan": "terbaru"}, open(prefs_path, "w"))
json.dump({"access_token": "dummy-token-rahasia"}, open(secure_path, "w"))
rows = db.execute("SELECT judul FROM drafts ORDER BY updated_at DESC").fetchall()
assert [r[0] for r in rows] == ["B", "A"]
db.execute("DELETE FROM drafts WHERE judul='A'"); db.commit()
assert db.execute("SELECT COUNT(*) FROM drafts").fetchone()[0] == 1
# logout
os.remove(secure_path)
prefs = json.load(open(prefs_path)); prefs.pop("nama"); json.dump(prefs, open(prefs_path, "w"))
prefs = json.load(open(prefs_path))
assert "nama" not in prefs and prefs["urutan"] == "terbaru"
assert not os.path.exists(secure_path)
assert db.execute("SELECT COUNT(*) FROM drafts").fetchone()[0] == 1
print("554-r2 PASS checklist: token hilang, nama hilang, urutan tetap, draf tetap")
