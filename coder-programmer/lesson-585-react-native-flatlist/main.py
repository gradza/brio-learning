
# Simulasi FlatList: hanya item terlihat yang dirender (virtualisasi).
class FlatList:
    def __init__(self,data,tinggi_item=50,tinggi_layar=400,overscan=2):
        self.data=data; self.ti=tinggi_item; self.tl=tinggi_layar; self.over=overscan
    @staticmethod
    def key_extractor(item): return str(item["id"])   # kunci stabil dari id data
    def render(self,offset=0):
        if not self.data: return {"kosong":True,"item":[]}   # ListEmptyComponent
        offset=max(0,min(offset,len(self.data)*self.ti-self.tl))  # scroll mentok di akhir
        awal=max(0,offset//self.ti-self.over)
        akhir=min(len(self.data),(offset+self.tl)//self.ti+1+self.over)
        return {"kosong":False,"item":self.data[awal:akhir],"awal":awal,"akhir":akhir}
    def tekan(self,id_):  # Pressable onPress
        return next((x for x in self.data if x["id"]==id_),None)

if __name__=="__main__":
    catatan=[{"id":i,"judul":f"Catatan {i}"} for i in range(1,41)]  # 40 item
    fl=FlatList(catatan)
    atas=fl.render(0); tengah=fl.render(1000); bawah=fl.render(100000)
    print("render atas:",len(atas["item"]),"dari",len(catatan))
    assert len(atas["item"])<=13 and len(atas["item"])<len(catatan)  # bukan semua!
    assert tengah["item"][0]["id"]>10                                # jendela bergeser
    assert bawah["item"][-1]["id"]==40                               # mentok di akhir
    assert FlatList([]).render()=={"kosong":True,"item":[]}          # keadaan kosong
    assert fl.tekan(7)["judul"]=="Catatan 7" and fl.tekan(999) is None
    kunci=[FlatList.key_extractor(x) for x in catatan]
    assert len(set(kunci))==40                                       # unik & stabil
    # Banding map di ScrollView: merender 40/40 sekaligus.
    assert len(catatan)==40 and len(atas["item"])<40
    print("OK 585: virtualisasi merender jendela kecil dari 40 item")
