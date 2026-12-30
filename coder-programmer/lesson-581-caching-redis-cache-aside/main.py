
# Cache-aside: cek cache -> hit kembalikan; miss ambil DB, simpan+TTL, kembalikan.
class FakeRedis:
    def __init__(self): self.data={}; self.jam=0
    def get(self,k):
        v=self.data.get(k)
        if v is None: return None
        nilai,kedaluwarsa=v
        if self.jam>=kedaluwarsa: del self.data[k]; return None  # TTL habis
        return nilai
    def setex(self,k,ttl,nilai): self.data[k]=(nilai,self.jam+ttl)
    def delete(self,k): self.data.pop(k,None)

class Database:
    def __init__(self): self.produk={42:"Sepatu"}; self.query=0
    def ambil(self,id_): self.query+=1; return self.produk.get(id_)
    def ubah(self,id_,nama): self.produk[id_]=nama

def ambil_produk(cache,db,id_,ttl=60):
    kunci=f"produk:{id_}"
    tersimpan=cache.get(kunci)
    if tersimpan is not None: return tersimpan,"hit"
    nilai=db.ambil(id_)                      # cache miss -> database
    if nilai is not None: cache.setex(kunci,ttl,nilai)
    return nilai,"miss"

if __name__=="__main__":
    cache,db=FakeRedis(),Database()
    assert ambil_produk(cache,db,42)==("Sepatu","miss") and db.query==1
    assert ambil_produk(cache,db,42)==("Sepatu","hit") and db.query==1  # DB tak disentuh
    db.ubah(42,"Sepatu Baru"); cache.delete("produk:42")               # invalidasi saat tulis
    assert ambil_produk(cache,db,42)==("Sepatu Baru","miss") and db.query==2
    cache.jam+=61                                                       # TTL 60 lewat
    assert ambil_produk(cache,db,42)[1]=="miss" and db.query==3
    assert ambil_produk(cache,db,99)==(None,"miss")                     # tidak ada: tak di-cache
    assert ambil_produk(cache,db,99)[1]=="miss"
    print(f"OK 581: hit menghemat query (total query DB={db.query}), TTL+invalidasi jalan")
