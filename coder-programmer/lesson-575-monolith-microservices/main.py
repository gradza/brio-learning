# Penilai keputusan arsitektur: skor kebutuhan pisah layanan
def keputusan(tim, beban_timpang, rilis_beda, skala_bagian):
    skor=0; alasan=[]
    if tim>=15: skor+=2; alasan.append("tim besar saling menginjak")
    if beban_timpang: skor+=2; alasan.append("satu bagian skala jauh lebih besar")
    if rilis_beda: skor+=1; alasan.append("ritme rilis/teknologi berbeda")
    if skala_bagian: skor+=1; alasan.append("bagian tertentu menekan")
    return ("microservices bertahap (keluarkan 1 modul)" if skor>=4 else "monolith modular"), skor, alasan
kasus=[("toko kecil tim 3",dict(tim=3,beban_timpang=False,rilis_beda=False,skala_bagian=False)),
       ("platform tim 40, pembayaran timpang",dict(tim=40,beban_timpang=True,rilis_beda=True,skala_bagian=True))]
for nama,kw in kasus:
    k,s,a=keputusan(**kw); print(nama,"->",k,"skor",s,a)
assert keputusan(**kasus[0][1])[0]=="monolith modular"
assert "microservices" in keputusan(**kasus[1][1])[0]
print("575 PASS keputusan berbasis bukti kebutuhan")
