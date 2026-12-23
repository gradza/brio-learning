import pandas as pd,io
rows=[("2026-12-01","A","Nasi",5,40000,5,"selesai"),("2026-12-01","A","Nasi",5,40000,5,"selesai"),
("2026-12-02","A","Ayam",12,20000,4,"selesai"),("2026-12-03","B","Sate",3,50000,None,"selesai"),
("2026-12-04","B","Sop",2,30000,3,"batal"),("2026-12-05","B","Ikan",4,60000,5,"selesai"),
("2026-12-06","C","Mie",None,25000,4,"selesai"),("2026-12-07","C","Bakso",6,30000,None,"selesai"),
("2026-12-08","C","Soto",2,35000,4,"selesai"),("2026-12-09","A","Rendang",2,70000,5,"selesai"),
("2026-12-10","B","Gulai",1,45000,4,"selesai"),("2026-12-11","C","Pecel",3,20000,None,"selesai"),
("2026-12-12","A","Teh",20,10000,4,"selesai"),("2026-12-13","B","Kopi",2,25000,5,"batal"),
("2026-12-14","C","Jus",4,15000,3,"selesai"),("2026-12-15","B","Roti",8,20000,4,"selesai"),
("2026-12-16","A","Salad",3,45000,4,"selesai"),("2026-12-16","A","Salad",3,45000,4,"selesai")]
df=pd.DataFrame(rows,columns=["tanggal","cabang","menu","jumlah","harga_satuan","rating","status"])
df.info(); print(df.isna().sum(),"duplikat",df.duplicated().sum())
df=df.drop_duplicates().copy(); df["tanggal"]=pd.to_datetime(df["tanggal"])
df["jumlah"]=pd.to_numeric(df["jumlah"],errors="coerce"); df=df.dropna(subset=["jumlah"])
# rating kosong dibiarkan NaN agar tidak mengarang kepuasan
selesai=df[df["status"]=="selesai"].copy()
selesai.loc[:,"omzet"]=selesai["jumlah"]*selesai["harga_satuan"]
saring=selesai[((selesai["omzet"]>=150000)&(selesai["rating"]>=4.0))|(selesai["jumlah"]>=10)]
print("saring",len(saring)); print(saring[["cabang","menu","omzet"]])
ringkas=(selesai.groupby("cabang").agg(total_omzet=("omzet","sum"),rata_rata_rating=("rating","mean"),
 jumlah_pesanan=("menu","count"),omzet_terbesar=("omzet","max")).sort_values("total_omzet",ascending=False).reset_index())
ringkas["kontribusi_persen"]=ringkas["total_omzet"]/ringkas["total_omzet"].sum()*100
ringkas["di_bawah_rata_rata"]=ringkas["total_omzet"]<ringkas["total_omzet"].mean()
print(ringkas)
assert abs(ringkas["kontribusi_persen"].sum()-100)<1e-9
print("Insight: cabang teratas omzet belum tentu rating tertinggi; fokus promosi menu omzet besar berating tinggi.")
print("OK 424 r3")
