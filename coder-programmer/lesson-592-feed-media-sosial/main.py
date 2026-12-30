
# Feed: fan-out on write vs read vs hibrida (selebritas pull, biasa push).
AMBANG_SELEB=1000
class Feed:
    def __init__(self):
        self.pengikut={}; self.unggahan={}; self.kotak={}; self._id=0
        self.tulis_fanout=0
    def ikuti(self,pengguna,diikuti):
        self.pengikut.setdefault(diikuti,set()).add(pengguna)
        self.kotak.setdefault(pengguna,[])
    def unggah(self,penulis,teks):
        self._id+=1; post={"id":self._id,"penulis":penulis,"teks":teks}
        self.unggahan.setdefault(penulis,[]).append(post)
        pengikut=self.pengikut.get(penulis,[])
        if len(pengikut)<=AMBANG_SELEB:          # biasa: fan-out on write (push)
            for p in pengikut:
                self.kotak.setdefault(p,[]).append(post); self.tulis_fanout+=1
        return post                               # seleb: tidak di-push, di-pull saat baca
    def baca_feed(self,pengguna,diikuti_list):
        hasil=list(self.kotak.get(pengguna,[]))   # dari push
        for d in diikuti_list:                    # seleb: fan-out on read (pull)
            if len(self.pengikut.get(d,[]))>AMBANG_SELEB:
                hasil+=self.unggahan.get(d,[])
        unik={p["id"]:p for p in hasil}
        return sorted(unik.values(),key=lambda p:-p["id"])  # terbaru dulu

if __name__=="__main__":
    f=Feed()
    for i in range(100): f.ikuti(f"u{i}","biasa")
    f.unggah("biasa","halo")
    assert f.tulis_fanout==100                    # 100 pengikut = 100 penulisan
    for i in range(100000): f.ikuti(f"s{i}","seleb")   # model 100rb (skala 1jt di catatan)
    f.ikuti("u0","seleb")
    sebelum=f.tulis_fanout
    f.unggah("seleb","pengumuman")
    assert f.tulis_fanout==sebelum                # seleb: NOL penulisan fan-out
    feed=f.baca_feed("u0",["biasa","seleb"])
    assert [p["teks"] for p in feed]==["pengumuman","halo"]  # gabungan urut waktu
    # Hitungan kasar latihan: 1 juta pengikut fan-out on write = 1.000.000 penulisan/unggahan.
    assert 1_000_000>AMBANG_SELEB
    print("OK 592: push 100 tulisan, seleb 0 tulisan, feed hibrida tergabung urut")
