# ETL idempoten: upsert berdasarkan kunci alami, jalan ulang = keadaan sama
import csv, io
sumber="id,nama,harga\n1,kopi,15000\n2,teh,8000\n1,kopi,16000\n"
def etl(teks, gudang):
    for row in csv.DictReader(io.StringIO(teks)):
        gudang[int(row["id"])]={"nama":row["nama"],"harga":int(row["harga"])}
    return gudang
g={}; etl(sumber,g); salinan=dict(g); etl(sumber,g)
assert g==salinan and g[1]["harga"]==16000 and len(g)==2
print("PASS 632 ETL idempoten", g)
