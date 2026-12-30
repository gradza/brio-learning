import json, pathlib, sqlite3, tempfile
class Prefs:  # tiruan SharedPreferences: key-value kecil di file JSON
    def __init__(self,path):
        self.path=pathlib.Path(path)
        self.data=json.loads(self.path.read_text()) if self.path.exists() else {}
    def set_bool(self,k,v): self.data[k]=bool(v); self.path.write_text(json.dumps(self.data))
    def get_bool(self,k,default=False): return self.data.get(k,default)
class SecureStorage:  # ABSTRAKSI saja — bukan Keychain/Keystore sungguhan
    def __init__(self): self._vault={}
    def write(self,k,v): self._vault[k]=v
    def read(self,k): return self._vault.get(k)
if __name__=="__main__":
    with tempfile.TemporaryDirectory() as td:
        p=pathlib.Path(td)/"prefs.json"
        Prefs(p).set_bool("tema_gelap",True)
        assert Prefs(p).get_bool("tema_gelap") is True   # bertahan setelah "restart"
        assert Prefs(p).get_bool("belum_ada") is False
        db=sqlite3.connect(pathlib.Path(td)/"app.db")     # data terstruktur: SQLite
        db.execute("CREATE TABLE catatan(id INTEGER PRIMARY KEY,isi TEXT)")
        db.execute("INSERT INTO catatan(isi) VALUES('offline tetap bisa')"); db.commit()
        assert db.execute("SELECT isi FROM catatan").fetchone()[0].startswith("offline")
        sec=SecureStorage(); sec.write("refresh_token","rahasia")
        assert sec.read("refresh_token")=="rahasia"
        assert "rahasia" not in p.read_text()  # token tidak bocor ke prefs
    print("554 OK prefs persisten + sqlite + secure-storage abstraction")
