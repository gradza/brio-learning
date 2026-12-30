
# Routing + fetching tanpa race condition: AbortController dimodelkan token batal.
import re
RUTE=[(re.compile(r"^/produk$"),"daftar"),(re.compile(r"^/produk/(\d+)$"),"detail")]
def cocokkan(path):
    for pola,nama in RUTE:
        m=pola.match(path)
        if m: return nama, (int(m.group(1)) if m.groups() else None)
    return "tidak-ditemukan", None

class Permintaan:  # AbortController: abort() membatalkan; hasil lama diabaikan
    def __init__(self): self.dibatalkan=False
    def abort(self): self.dibatalkan=True

class LayarDetail:
    def __init__(self, api): self.api=api; self.status="idle"; self.data=None; self.error=""; self.aktif=None
    def buka(self, id_):
        if self.aktif: self.aktif.abort()          # pindah detail -> batalkan yang lama
        req=Permintaan(); self.aktif=req; self.status="loading"; self.error=""
        return req
    def selesai(self, req, id_):
        hasil=self.api(id_)                        # respons datang (mungkin terlambat)
        if req.dibatalkan: return "diabaikan"      # race dicegah di sini
        if hasil is None:
            self.status="error"; self.error=f"produk {id_} tidak ditemukan"
        else:
            self.status="sukses"; self.data=hasil
        return self.status

if __name__=="__main__":
    assert cocokkan("/produk")==("daftar",None)
    assert cocokkan("/produk/42")==("detail",42)
    assert cocokkan("/acak")[0]=="tidak-ditemukan"
    api=lambda i: {42:"Sepatu",43:"Tas"}.get(i)
    layar=LayarDetail(api)
    r42=layar.buka(42); assert layar.status=="loading"
    r43=layar.buka(43)                              # pengguna pindah cepat
    assert layar.selesai(r43,43)=="sukses" and layar.data=="Tas"
    assert layar.selesai(r42,42)=="diabaikan"       # respons lama datang belakangan
    assert layar.data=="Tas"                        # tidak menimpa data baru
    r99=layar.buka(99); assert layar.selesai(r99,99)=="error" and "99" in layar.error
    print("OK 580: rute, loading/error/sukses, respons basi diabaikan")
