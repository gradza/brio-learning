import pandas as pd
df=pd.DataFrame({"kategori":["Minuman","Makanan","Minuman","Makanan","Minuman"],
                 "total":[500000,300000,900000,200000,790000]})
ringkas=df.groupby("kategori")["total"].agg(["sum","count","mean"]).sort_values("sum",ascending=False)
besar=df[df["total"]>=500000]
assert ringkas.loc["Minuman","sum"]==2190000 and ringkas.loc["Makanan","sum"]==500000
assert len(besar)==3 and ringkas.index[0]=="Minuman"
print("424 OK pandas nyata",pd.__version__); print(ringkas)
