import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
hari=["Sen","Sel","Rab","Kam","Jum","Sab","Min"]
penjualan=[120,95,110,130,180,240,210]  # ribu rupiah
fig,ax=plt.subplots()
ax.plot(hari,penjualan,marker="o")
ax.set_title("Penjualan Harian 7 Hari (ribu rupiah)")
ax.set_xlabel("Hari"); ax.set_ylabel("Ribu rupiah")
ax.set_ylim(0,max(penjualan)*1.15)
fig.tight_layout(); fig.savefig("penjualan.png",dpi=120)
tertinggi=hari[penjualan.index(max(penjualan))]; terendah=hari[penjualan.index(min(penjualan))]
assert (tertinggi,terendah)==("Sab","Sel")
print(f"568 PASS grafik garis tersimpan penjualan.png; tertinggi {tertinggi} {max(penjualan)}, terendah {terendah} {min(penjualan)} (ribu rupiah)")
# Kesimpulan: penjualan memuncak Sabtu (240) dan terendah Selasa (95) ribu rupiah.
