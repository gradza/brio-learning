import pathlib
import pandas as pd
here=pathlib.Path(__file__).parent
df=pd.read_csv(here/"penjualan.csv")
assert df.shape==(6,4)
print(df.head(3).to_string(index=False)); print(df.dtypes.to_string())
assert df.isna().sum().sum()==0
df["pendapatan"]=df["jumlah"]*df["harga"]
per_produk=df.groupby("produk")["pendapatan"].sum().sort_values(ascending=False)
assert per_produk.to_dict()=={"Kopi":45000,"Teh":40000,"Roti":48000}
top3=per_produk.head(3); assert list(top3.index)==["Roti","Kopi","Teh"]
besar=df[df["pendapatan"]>=30000]; assert len(besar)==3  # 30000,30000,32000  # filter boolean
assert isinstance(df["produk"], pd.Series)
print("552 OK\n",top3.to_string())
