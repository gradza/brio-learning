# Review 426 r2 - Belanja Offline: SQLite + key-value + secure storage (simulasi file).
import json, os, sqlite3
DIR = os.path.dirname(os.path.abspath(__file__))
DB, PREFS, SECURE = (os.path.join(DIR, n) for n in ("belanja.db", "prefs.json", "secure.json"))
for p in (DB, PREFS, SECURE):
    if os.path.exists(p): os.remove(p)

class BelanjaOffline:
    def __init__(self):
        self.db = sqlite3.connect(DB)
        self.db.execute("""CREATE TABLE IF NOT EXISTS item(
            id INTEGER PRIMARY KEY, nama TEXT, jumlah INTEGER,
            kategori TEXT, dibeli INTEGER DEFAULT 0)""")
        self.prefs = json.load(open(PREFS)) if os.path.exists(PREFS) else {}
        self.secure = json.load(open(SECURE)) if os.path.exists(SECURE) else {}
    def _simpan(self):
        json.dump(self.prefs, open(PREFS, "w")); json.dump(self.secure, open(SECURE, "w"))
    def tambah(self, nama, jumlah, kategori):
        cur = self.db.execute("INSERT INTO item(nama,jumlah,kategori) VALUES(?,?,?)",
                              (nama, jumlah, kategori)); self.db.commit(); return cur.lastrowid
    def tandai_selesai(self, item_id):
        self.db.execute("UPDATE item SET dibeli=1 WHERE id=?", (item_id,)); self.db.commit()
    def hapus(self, item_id):
        self.db.execute("DELETE FROM item WHERE id=?", (item_id,)); self.db.commit()
    def belum_dibeli(self, kategori=None):
        q = "SELECT nama FROM item WHERE dibeli=0"
        args = ()
        if kategori: q += " AND kategori=?"; args = (kategori,)
        return [r[0] for r in self.db.execute(q + " ORDER BY id", args)]
    def set_pref(self, k, v): self.prefs[k] = v; self._simpan()
    def login(self, token): self.secure["token"] = token; self._simpan()
    def logout(self): self.secure.pop("token", None); self._simpan()  # hanya token hilang

app = BelanjaOffline()
a = app.tambah("Beras", 1, "pokok"); b = app.tambah("Sabun", 2, "rumah")
app.tambah("Telur", 10, "pokok")
app.tandai_selesai(b)
assert app.belum_dibeli() == ["Beras", "Telur"]
assert app.belum_dibeli("pokok") == ["Beras", "Telur"]
assert app.belum_dibeli("rumah") == []
app.hapus(a); assert app.belum_dibeli() == ["Telur"]
app.set_pref("filter", "pokok"); app.set_pref("nama", "Melatix")
app.login("token-dummy-rahasia")
app2 = BelanjaOffline()  # tutup-buka aplikasi
assert app2.belum_dibeli() == ["Telur"]
assert app2.prefs == {"filter": "pokok", "nama": "Melatix"}
assert app2.secure.get("token") == "token-dummy-rahasia"
app2.logout()
app3 = BelanjaOffline()
assert "token" not in app3.secure                      # token hilang
assert app3.belum_dibeli() == ["Telur"]                 # daftar tetap
assert app3.prefs["nama"] == "Melatix"                  # preferensi tetap
print("426 r2 OK: SQLite CRUD+filter, prefs persisten, logout hanya hapus token")
