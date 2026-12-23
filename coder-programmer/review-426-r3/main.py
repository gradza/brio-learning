# Review 426 r3 - Pengeluaran Offline Terkunci: SQLite SUM + prefs + secure PIN.
import json, os, sqlite3
DIR = os.path.dirname(os.path.abspath(__file__))
DB, PREFS, SECURE = (os.path.join(DIR, n) for n in ("pengeluaran.db", "prefs.json", "secure.json"))
for p in (DB, PREFS, SECURE):
    if os.path.exists(p): os.remove(p)

class PengeluaranOffline:
    def __init__(self):
        self.db = sqlite3.connect(DB)
        self.db.execute("""CREATE TABLE IF NOT EXISTS pengeluaran(
            id INTEGER PRIMARY KEY, judul TEXT, jumlah INTEGER,
            kategori TEXT, tanggal TEXT)""")
        self.prefs = json.load(open(PREFS)) if os.path.exists(PREFS) else {}
        self.secure = json.load(open(SECURE)) if os.path.exists(SECURE) else {}
    def _simpan(self):
        json.dump(self.prefs, open(PREFS, "w")); json.dump(self.secure, open(SECURE, "w"))
    def tambah(self, judul, jumlah, kategori, tanggal):
        cur = self.db.execute(
            "INSERT INTO pengeluaran(judul,jumlah,kategori,tanggal) VALUES(?,?,?,?)",
            (judul, jumlah, kategori, tanggal)); self.db.commit(); return cur.lastrowid
    def hapus(self, pid):
        self.db.execute("DELETE FROM pengeluaran WHERE id=?", (pid,)); self.db.commit()
    def daftar(self):
        urut = "jumlah DESC" if self.prefs.get("urutan") == "terbesar" else "tanggal DESC, id DESC"
        q = "SELECT judul,jumlah,kategori FROM pengeluaran"
        args = ()
        if self.prefs.get("filter"):
            q += " WHERE kategori=?"; args = (self.prefs["filter"],)
        return list(self.db.execute(q + f" ORDER BY {urut}", args))
    def total_bulan(self, bulan):  # SUM di query, bukan jumlah manual di memori
        return self.db.execute(
            "SELECT COALESCE(SUM(jumlah),0) FROM pengeluaran WHERE substr(tanggal,1,7)=?",
            (bulan,)).fetchone()[0]
    def set_pref(self, k, v): self.prefs[k] = v; self._simpan()
    def kunci(self, pin): self.secure["pin"] = pin; self._simpan()
    def logout(self): self.secure.pop("pin", None); self._simpan()

app = PengeluaranOffline()
app.tambah("Beras", 60000, "pokok", "2026-12-02")
app.tambah("Bensin", 50000, "transport", "2026-12-05")
id_kopi = app.tambah("Kopi", 20000, "jajan", "2026-12-06")
app.tambah("Telur", 30000, "pokok", "2026-12-07")
app.tambah("Listrik", 150000, "rumah", "2026-12-10")
app.tambah("Buku", 80000, "belajar", "2026-11-20")  # bulan lalu
assert app.total_bulan("2026-12") == 310000
app.hapus(id_kopi); assert app.total_bulan("2026-12") == 290000
app.set_pref("filter", "pokok"); app.set_pref("urutan", "terbesar")
app.kunci("1234")
app2 = PengeluaranOffline()  # tutup-buka: data + preferensi pulih
assert app2.prefs == {"filter": "pokok", "urutan": "terbesar"}
assert app2.daftar() == [("Beras", 60000, "pokok"), ("Telur", 30000, "pokok")]
assert app2.secure.get("pin") == "1234"
app2.logout()
app3 = PengeluaranOffline()
assert "pin" not in app3.secure and app3.total_bulan("2026-12") == 290000
assert app3.prefs["filter"] == "pokok"
print("426 r3 OK: 6 pengeluaran, SUM bulan ini, filter/urutan pulih, logout hanya PIN")
print("Alasan: SQLite untuk data terstruktur+query SUM/filter; key-value untuk")
print("preferensi kecil; secure storage untuk PIN/token yang sensitif.")
