# Simulasi pengingat lokal + fallback izin ditolak (pengganti API mobile)
class Notif:
 def __init__(self,izin): self.izin=izin; self.terjadwal=[]; self.inbox=[]
 def jadwalkan(self,detik,pesan,layar):
  item={"detik":detik,"pesan":pesan,"data":{"layar":layar}}
  (self.terjadwal if self.izin else self.inbox).append(item); return item
 def token(self,instalasi): return f"push-token-{instalasi}"  # tujuan instalasi
n=Notif(True); n.jadwalkan(60,"Minum air","/pengingat")
m=Notif(False); m.jadwalkan(60,"Minum air","/pengingat")
assert n.terjadwal[0]["data"]["layar"]=="/pengingat" and len(m.inbox)==1
print("OK 458 token",n.token("hp-1"))
