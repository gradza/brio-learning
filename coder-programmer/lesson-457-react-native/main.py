# Simulasi FlatList windowing (pengganti runtime RN): render hanya jendela terlihat
aktivitas=[f"Aktivitas {i}" for i in range(30)]
def jendela(offset,tinggi_item=50,tinggi_layar=400):
 awal=max(0,offset//tinggi_item-2); akhir=min(len(aktivitas),awal+tinggi_layar//tinggi_item+4)
 return aktivitas[awal:akhir]
assert len(jendela(0))<=12 and len(aktivitas)==30
# View = pengganti div; teks besar: ukuran font diskalakan, layout fleksibel
def layout(lebar,font_scale): return {"kolom":1 if lebar<400 else 2,"font":16*font_scale}
assert layout(320,1.5)=={"kolom":1,"font":24.0}
print("OK 457 render",len(jendela(0)),"dari 30")
