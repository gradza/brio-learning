import json,sqlite3,hashlib,hmac,os
class Preferensi:
    def __init__(self): self.data={}
    def simpan(self,k,v): self.data[k]=v
    def ambil(self,k,default=None): return self.data.get(k,default)
def hash_token(token,salt=os.urandom(8)):
    return salt.hex()+":"+hashlib.pbkdf2_hmac("sha256",token.encode(),salt,1000).hex()
def cek_token(token,tersimpan):
    salt_hex,hash_hex=tersimpan.split(":")
    hitung=hashlib.pbkdf2_hmac("sha256",token.encode(),bytes.fromhex(salt_hex),1000).hex()
    return hmac.compare_digest(hitung,hash_hex)
if __name__=="__main__":
    p=Preferensi(); p.simpan("tema","gelap"); assert p.ambil("tema")=="gelap"
    db=sqlite3.connect(":memory:"); db.execute("CREATE TABLE catatan(id INTEGER PRIMARY KEY,isi TEXT)")
    db.execute("INSERT INTO catatan(isi) VALUES('offline dulu')")
    assert db.execute("SELECT isi FROM catatan").fetchone()[0]=="offline dulu"
    h=hash_token("token-rahasia"); assert cek_token("token-rahasia",h) and not cek_token("salah",h)
    print("426 OK preferensi + SQLite lokal + token ter-hash (di perangkat nyata: Keychain/Keystore)")
