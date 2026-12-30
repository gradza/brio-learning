# SEBELUM: fungsi panjang campur hitung+format+validasi (perilaku dicatat test dulu)
def proses_lama(harga,jumlah,member):
    if harga<0 or jumlah<=0: return "ERROR"
    total=harga*jumlah
    diskon=total*0.1 if total>=500000 else 0
    if member: diskon+=total*0.05
    bayar=total-diskon
    return f"Rp{bayar:,.0f}".replace(",",".")
# Characterization test: perilaku saat ini, termasuk kasus tepi
KASUS=[(100000,6,False,"Rp540.000"),(100000,2,False,"Rp200.000"),
       (100000,6,True,"Rp510.000"),(-1,1,False,"ERROR"),(1000,0,False,"ERROR")]
for h,j,m,exp in KASUS: assert proses_lama(h,j,m)==exp
# SESUDAH: ekstrak fungsi bernama jelas, perilaku sama persis
def hitung_diskon(total,member):
    d=total*0.1 if total>=500000 else 0
    return d+(total*0.05 if member else 0)
def format_rupiah(n): return f"Rp{n:,.0f}".replace(",",".")
def proses_baru(harga,jumlah,member):
    if harga<0 or jumlah<=0: return "ERROR"
    total=harga*jumlah
    return format_rupiah(total-hitung_diskon(total,member))
for h,j,m,exp in KASUS: assert proses_baru(h,j,m)==exp==proses_lama(h,j,m)
print("559 OK refactoring terbukti perilaku identik di",len(KASUS),"kasus")
