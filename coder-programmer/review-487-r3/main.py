
"""487 r3: penjualan 6 cabang x 14 hari, broadcasting, z-score, outlier."""
import numpy as np
rng=np.random.default_rng(42)
penjualan=rng.integers(20,121,size=(6,14))
target=np.array([[70],[60],[80],[55],[75],[65]])
selisih=penjualan-target
faktor=np.linspace(0.9,1.1,14)
teradjustasi=penjualan*faktor
assert selisih.shape==(6,14) and teradjustasi.shape==(6,14)
total_cabang=penjualan.sum(axis=1); rata_cabang=penjualan.mean(axis=1)
rata_hari=penjualan.mean(axis=0)
terbaik=int(np.argmax(total_cabang)); hari_terendah=int(np.argmin(rata_hari))
kontribusi=total_cabang/total_cabang.sum()*100
z=(penjualan-penjualan.mean(axis=1,keepdims=True))/penjualan.std(axis=1,keepdims=True)
assert z.shape==(6,14)
outlier=np.where((z>1.5)|(z<-1.5),1,0)
print("penjualan:\n",penjualan)
print("selisih thd target:\n",selisih)
print("faktor per hari:",np.round(faktor,3))
print("total per cabang:",total_cabang,"| rata-rata:",np.round(rata_cabang,2))
print("rata-rata per hari:",np.round(rata_hari,2))
print(f"cabang total tertinggi: indeks {terbaik} ({total_cabang[terbaik]})")
print(f"hari rata-rata terendah: indeks {hari_terendah} ({rata_hari[hari_terendah]:.2f})")
print("kontribusi % per cabang:",np.round(kontribusi,2),"| jumlah",round(kontribusi.sum(),6))
print("z-score:\n",np.round(z,2))
print("outlier per cabang:",outlier.sum(axis=1),"| total outlier:",int(outlier.sum()))
assert abs(kontribusi.sum()-100)<1e-9
print("487 r3 OK")
