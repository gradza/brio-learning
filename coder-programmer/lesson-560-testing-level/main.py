import hashlib, re, sqlite3
# UNIT: fungsi murni terisolasi
def email_valid(e):
    return bool(re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+",e or ""))
assert email_valid("[EMAIL-REDACTED]")
assert not email_valid("rani@") and not email_valid("tanpa-at.com") and not email_valid("")
# INTEGRATION: endpoint-logika + database sungguhan (sqlite uji)
class Layanan:
    def __init__(self):
        self.db=sqlite3.connect(":memory:")
        self.db.execute("CREATE TABLE users(email TEXT UNIQUE,hash TEXT)")
    def daftar(self,email,pw):
        if not email_valid(email): return 422
        try:
            self.db.execute("INSERT INTO users VALUES(?,?)",
                (email,hashlib.sha256(pw.encode()).hexdigest())); self.db.commit()
        except sqlite3.IntegrityError: return 409
        return 201
    def login(self,email,pw):
        r=self.db.execute("SELECT hash FROM users WHERE email=?",(email,)).fetchone()
        return 200 if r and r[0]==hashlib.sha256(pw.encode()).hexdigest() else 401
svc=Layanan()
assert svc.daftar("[EMAIL-REDACTED]","sandi")==201
assert svc.daftar("[EMAIL-REDACTED]","sandi")==409
assert svc.daftar("rusak","sandi")==422
# E2E (skenario disimulasikan): daftar -> login -> halaman utama
def skenario_e2e():
    s=Layanan(); langkah=[]
    langkah.append(("buka halaman daftar",200))
    langkah.append(("kirim formulir",s.daftar("[EMAIL-REDACTED]","rahasia")))
    langkah.append(("login",s.login("[EMAIL-REDACTED]","rahasia")))
    langkah.append(("sandi salah ditolak",s.login("[EMAIL-REDACTED]","salah")))
    assert [k for _,k in langkah]==[200,201,200,401]
    return langkah
print("560 OK unit+integration+e2e-simulasi",skenario_e2e())
