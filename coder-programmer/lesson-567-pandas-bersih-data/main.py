import pandas as pd
rows=[(" rani "," jakarta ","15000"),("BUDI","Jakarta","20000"),("Rani","Jakarta","15000"),
("sari","bandung","bukan angka"),("Dedi"," Bandung ","12000"),("Eka","","9000"),
("Fajar","Surabaya",""),("gita","surabaya","17500"),("Hadi","Jakarta","15000"),("Intan","Bandung","11000")]
df=pd.DataFrame(rows,columns=["nama","kota","harga"])
print("SEBELUM:\n",df.to_string(index=False))
df["nama"]=df["nama"].str.strip().str.title()
df["kota"]=df["kota"].str.strip().str.title()
df["harga"]=pd.to_numeric(df["harga"],errors="coerce")  # gagal -> NaN
sebelum=len(df)
df=df.drop_duplicates().dropna(subset=["harga"]).reset_index(drop=True)
df=df[df["kota"]!=""].reset_index(drop=True)
print("\nSESUDAH:\n",df.to_string(index=False))
print(f"baris {sebelum} -> {len(df)}")
assert len(df)==6 and df["harga"].dtype.kind in "fi" and not df["nama"].str.contains(r"^\s|\s$").any()
assert set(df["kota"])=={"Jakarta","Bandung","Surabaya"}
print("567 PASS pandas",pd.__version__)
