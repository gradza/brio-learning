
# Notifikasi lokal + izin + batas background task (model alur, bukan perangkat).
class SistemNotifikasi:
    def __init__(self, izin="belum-diminta"):
        self.izin=izin; self.terjadwal=[]; self.jam=0
    def minta_izin(self, pengguna_setuju, konteks):
        # Minta izin pada momen masuk akal (setelah penjelasan), bukan saat buka pertama.
        if not konteks: return "tunda: jelaskan dulu manfaatnya"
        self.izin="diizinkan" if pengguna_setuju else "ditolak"
        return self.izin
    def jadwalkan(self, pesan, menit_lagi):
        if self.izin!="diizinkan":
            return {"ok":False,"pesan_sopan":"Tidak apa-apa, pengingat bisa diaktifkan kapan saja di Pengaturan."}
        self.terjadwal.append({"pesan":pesan,"pada":self.jam+menit_lagi*60})
        return {"ok":True}
    def maju(self, detik):
        self.jam+=detik
        jatuh=[n for n in self.terjadwal if n["pada"]<=self.jam]
        self.terjadwal=[n for n in self.terjadwal if n["pada"]>self.jam]
        return jatuh

def background_boleh(jenis, baterai_persen, jendela_os):
    # OS membatasi demi baterai & privasi: sinkronisasi menunggu jendela, bukan bebas.
    if baterai_persen<15: return False,"baterai rendah: tunda"
    if not jendela_os: return False,"di luar jendela background OS"
    return True,"jalan dalam jendela"

if __name__=="__main__":
    s=SistemNotifikasi()
    assert s.minta_izin(True,konteks="").startswith("tunda")
    assert s.jadwalkan("belajar",1)["ok"] is False       # belum izin
    assert s.minta_izin(True,konteks="tombol aktifkan pengingat")=="diizinkan"
    assert s.jadwalkan("belajar 19.00",1)["ok"]
    assert s.maju(59)==[] and len(s.maju(1))==1          # jatuh tepat 1 menit
    tolak=SistemNotifikasi(); tolak.minta_izin(False,konteks="tombol pengingat")
    r=tolak.jadwalkan("x",1); assert not r["ok"] and "Pengaturan" in r["pesan_sopan"]
    assert background_boleh("sinkronisasi",10,True)[0] is False
    assert background_boleh("sinkronisasi",80,False)[0] is False
    assert background_boleh("sinkronisasi",80,True)[0] is True
    print("OK 586: izin kontekstual, jadwal 1 menit, penolakan sopan, batas background")
