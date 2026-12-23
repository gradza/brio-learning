# Simulasi logika state React (pengganti runtime React): immutable + functional update
class Counter:
 def __init__(self,harga): self.state={"qty":0}; self.harga=harga
 def set_state(self,fn): self.state=fn(self.state)  # referensi baru
 def tambah(self): self.set_state(lambda s:{**s,"qty":s["qty"]+1})
 def kurang(self): self.set_state(lambda s:{**s,"qty":max(0,s["qty"]-1)})
 @property
 def total(self): return self.state["qty"]*self.harga  # turunan, bukan state
c=Counter(20000); old=c.state; c.tambah(); c.tambah(); c.kurang(); c.kurang(); c.kurang()
assert c.state["qty"]==0 and c.total==0 and old is not c.state
items=["Buku"]; new=[*items,"Pensil"]; assert items==["Buku"] and new!=items
print("OK 451 qty",c.state,"total turunan",c.total)
