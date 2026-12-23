# SEBELUM: bersarang, sulit dibaca
def harga_akhir_lama(harga,member):
    if member:
        if harga>100000: return harga*0.8
        else: return harga*0.9
    else:
        if harga>100000: return harga*0.95
        else: return harga
# SESUDAH: guard + tabel diskon, perilaku sama
def harga_akhir(harga,member):
    diskon={(True,True):0.8,(True,False):0.9,(False,True):0.95,(False,False):1.0}
    return harga*diskon[(member,harga>100000)]
if __name__=="__main__":
    kasus=[(50000,True),(200000,True),(50000,False),(200000,False),(100000,True)]
    for h,m in kasus: assert harga_akhir(h,m)==harga_akhir_lama(h,m),(h,m)
    print("431 OK refactoring ekuivalen di",len(kasus),"kasus termasuk batas 100000")
