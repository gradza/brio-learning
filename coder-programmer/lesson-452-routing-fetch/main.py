# Simulasi routing /produk/:id + guard respons basi (pengganti React Router)
DB={1:{"nama":"Kopi"},2:{"nama":"Teh"}}
class Detail:
 def __init__(self): self.req=0; self.state=("idle",None)
 def buka(self,pid):
  self.req+=1; token=self.req; self.state=("loading",None); return token
 def terima(self,token,pid):
  if token!=self.req: return "diabaikan-basi"
  if pid not in DB: self.state=("error",pid); return "error"
  self.state=("sukses",DB[pid]); return "sukses"
d=Detail(); t1=d.buka(1); t2=d.buka(2)  # id berubah -> fetch ulang
assert d.terima(t1,1)=="diabaikan-basi" and d.terima(t2,2)=="sukses"
assert d.state==("sukses",{"nama":"Teh"})
print("OK 452",d.state)
