
# URL shortener: base62 dari ID naik, cache redirect, rate limit, 404.
ALFABET="0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ"
def base62(n):
    if n==0: return "0"
    s=""
    while n: n,r=divmod(n,62); s=ALFABET[r]+s
    return s

class Shortener:
    def __init__(self,batas_per_menit=5):
        self.db={}; self.cache={}; self.id_berikut=1000
        self.batas=batas_per_menit; self.jam=0; self.buat_log=[]
        self.hit_cache=0; self.baca_db=0
    def buat(self,url):
        self.buat_log=[t for t in self.buat_log if self.jam-t<60]
        if len(self.buat_log)>=self.batas: return None,"rate-limit"
        kode=base62(self.id_berikut); self.id_berikut+=1
        self.db[kode]=url; self.buat_log.append(self.jam)
        return kode,"ok"
    def redirect(self,kode):
        if kode in self.cache: self.hit_cache+=1; return self.cache[kode]
        self.baca_db+=1; url=self.db.get(kode)
        if url: self.cache[kode]=url            # bacaan jauh > tulisan -> cache
        return url                               # None -> 404

if __name__=="__main__":
    assert base62(0)=="0" and base62(61)=="Z" and base62(62)=="10"
    assert len(base62(62**4))==5                 # ID besar tetap kode singkat
    s=Shortener()
    kode,_=s.buat("https://contoh.id/artikel-panjang")
    assert kode and s.redirect(kode)=="https://contoh.id/artikel-panjang"
    for _ in range(9): s.redirect(kode)
    assert s.baca_db==1 and s.hit_cache==9       # 10 redirect, 1x DB
    assert s.redirect("tidakada") is None        # 404
    for i in range(4): assert s.buat(f"https://x.id/{i}")[1]=="ok"
    assert s.buat("https://x.id/lebih")== (None,"rate-limit")
    s.jam+=61; assert s.buat("https://x.id/lagi")[1]=="ok"   # jendela lewat
    print(f"OK 591: kode {kode}, cache hit {s.hit_cache}/10 redirect, rate limit jalan")
