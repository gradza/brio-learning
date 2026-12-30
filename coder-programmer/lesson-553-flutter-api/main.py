import json
from dataclasses import dataclass
@dataclass
class Pengguna:
    id:int; nama:str; email:str
    @classmethod
    def from_json(cls,m):
        return cls(id=int(m["id"]),nama=str(m["name"]),email=str(m["email"]))
class Halaman:  # simulasi State Flutter + mounted
    def __init__(self): self.mounted=True; self.status="loading"; self.data=[]; self.pesan=""
    def set_state(self,**kw):
        if not self.mounted: raise RuntimeError("setState setelah dispose")
        for k,v in kw.items(): setattr(self,k,v)
def ambil(transport,halaman):
    if not halaman.mounted: return "dibatalkan: widget sudah pergi"
    halaman.set_state(status="loading",pesan="")
    try:
        status,body=transport()  # timeout/status ditiru transport
        if status!=200: raise RuntimeError(f"HTTP {status}")
        data=[Pengguna.from_json(m) for m in json.loads(body)]
        if not halaman.mounted: return "dibatalkan: widget sudah pergi"
        halaman.set_state(status="sukses" if data else "kosong",data=data)
    except Exception as e:
        if not halaman.mounted: return "dibatalkan: widget sudah pergi"
        halaman.set_state(status="error",pesan=f"{e} — Coba Lagi")
    return halaman.status
if __name__=="__main__":
    h=Halaman()
    assert ambil(lambda:(200,'[{"id":1,"name":"Rani","email":"[EMAIL-REDACTED]"}]'),h)=="sukses"
    assert h.data[0]==Pengguna(1,"Rani","[EMAIL-REDACTED]")
    assert ambil(lambda:(500,"[]"),Halaman())=="error"
    assert ambil(lambda:(200,"[]"),Halaman())=="kosong"
    h2=Halaman(); h2.mounted=False
    assert ambil(lambda:(200,"[]"),h2).startswith("dibatalkan")
    print("553 OK model fromJson + loading/error/kosong/mounted (simulasi)")
