# StorageService terpusat. Keputusan: mata uang/onboarding=SharedPrefs(JSON,
# non-sensitif, tetap), expenses=SQLite ber-userId (terstruktur, hapus/isolasi
# saat logout), token=Secure stub (sensitif, hapus saat logout).
import json, os, sqlite3, tempfile
class StorageService:
    def __init__(self, d):
        self.prefs_p = os.path.join(d, "prefs.json"); self.secure_p = os.path.join(d, "secure.json")
        self.db = sqlite3.connect(os.path.join(d, "app.db"))
        self.db.execute("CREATE TABLE expenses(id INTEGER PRIMARY KEY, userId TEXT, judul TEXT, jumlah INTEGER, createdAt TEXT)")
        if not os.path.exists(self.prefs_p): json.dump({"mata_uang": "IDR", "onboarding": True}, open(self.prefs_p, "w"))
    def login(self, user): json.dump({"user": user, "token": "dummy"}, open(self.secure_p, "w"))
    def user_aktif(self):
        if not os.path.exists(self.secure_p): return None  # token kosong: tidak crash
        return json.load(open(self.secure_p)).get("user")
    def tambah(self, judul, jumlah):
        self.db.execute("INSERT INTO expenses(userId,judul,jumlah,createdAt) VALUES(?,?,?,datetime('now'))",
                        (self.user_aktif(), judul, jumlah)); self.db.commit()
    def daftar(self):
        return self.db.execute("SELECT judul FROM expenses WHERE userId=?", (self.user_aktif(),)).fetchall()
    def logout(self):
        user = self.user_aktif()
        if os.path.exists(self.secure_p): os.remove(self.secure_p)
        self.db.execute("DELETE FROM expenses WHERE userId=?", (user,)); self.db.commit()

s = StorageService(tempfile.mkdtemp())
assert s.user_aktif() is None
s.login("A"); prefs = json.load(open(s.prefs_p)); prefs["mata_uang"] = "USD"; json.dump(prefs, open(s.prefs_p, "w"))
s.tambah("kopi", 20000); s.tambah("buku", 50000); assert len(s.daftar()) == 2
s.logout(); assert s.user_aktif() is None
s.login("B"); assert s.daftar() == [], "pengeluaran A tidak terlihat B"
assert json.load(open(s.prefs_p))["mata_uang"] == "USD"
print("554-r3 PASS logout aman perangkat bersama")
