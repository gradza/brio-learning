import pandas as pd,io
csv="""judul,genre,durasi_hari,rating
Algoritma Dasar,Pemrograman,10,5
Python Praktis,Pemrograman,7,
Sejarah Nusantara,Sejarah,14,4
Perang Dunia,Sejarah,,3
Novel Senja,Fiksi,5,5
Cerita Rakyat,Fiksi,21,4
Data Science,Pemrograman,12,4
Biografi Tokoh,Sejarah,9,
Puisi Modern,Fiksi,3,3
Machine Learning,Pemrograman,18,5
Atlas Dunia,Referensi,6,4
Kamus Bahasa,Referensi,,5
"""
df=pd.read_csv(io.StringIO(csv)); print(df.head()); print(df.isna().sum())
# durasi kosong dihapus (inti analisis), rating kosong diisi median (tetap pakai baris)
bersih=df.dropna(subset=["durasi_hari"]).copy()
bersih["rating"]=bersih["rating"].fillna(bersih["rating"].median())
saring=bersih[(bersih["durasi_hari"]<=14)&(bersih["rating"]>=4)]
print("tersisa",len(saring)); assert len(saring)==7
ringkas=(saring.groupby("genre").agg(jumlah_buku=("judul","count"),rata_rata_rating=("rating","mean"),total_durasi=("durasi_hari","sum"))
 .sort_values(["rata_rata_rating","jumlah_buku"],ascending=False))
print(ringkas); assert len(ringkas)==4
print("Kesimpulan: rating tertinggi perlu hati-hati bila jumlah_buku kecil.")
print("OK 424 r2")
