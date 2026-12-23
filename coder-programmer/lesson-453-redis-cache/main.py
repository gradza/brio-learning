# Pengganti Redis: cache in-memory TTL+invalidasi (Redis tidak dipasang di VM)
import time
class Cache:
 def __init__(self): self.d={}; self.hit=self.miss=0
 def get(self,k):
  v=self.d.get(k)
  if v and v[1]>time.time(): self.hit+=1; return v[0]
  self.miss+=1; return None
 def set(self,k,v,ttl): self.d[k]=(v,time.time()+ttl)
 def delete(self,k): self.d.pop(k,None)
db={1:"harga-100"}; cache=Cache()
def detail(i):
 v=cache.get(f"produk:{i}")
 if v is None: v=db[i]; cache.set(f"produk:{i}",v,0.2)
 return v
assert detail(1)=="harga-100" and detail(1)=="harga-100" and cache.hit==1
db[1]="harga-120"; cache.delete("produk:1")  # invalidasi saat update
assert detail(1)=="harga-120"
time.sleep(0.25); assert detail(1)=="harga-120" and cache.miss>=3  # TTL habis
print("OK 453 hit",cache.hit,"miss",cache.miss)
