"""504: ETL CSV 10 baris (2 rusak), bersih+karantina, idempotent."""
import csv, pathlib
HERE = pathlib.Path(__file__).parent
mentah = """id,tanggal,produk,jumlah,harga
1,2026-12-20,buku,2,60000
2,2026-12-20,tas,1,40000
3,2026-12-20,pensil,10,5000
4,2026-12-21,buku,1,60000
5,2026-12-21,,3,10000
6,2026-12-21,tas,dua,40000
7,2026-12-21,pensil,5,5000
8,2026-12-21,buku,3,60000
9,2026-12-21,tas,2,40000
10,2026-12-21,pensil,1,5000
"""
(HERE/"penjualan-mentah.csv").write_text(mentah)

def pipeline():
    bersih, karantina = {}, []          # dict per id -> jalankan ulang tak menggandakan
    for baris in csv.DictReader(mentah.splitlines()):
        try:
            if not baris["produk"]: raise ValueError("produk kosong")
            jumlah = int(baris["jumlah"]); harga = int(baris["harga"])
            if jumlah <= 0 or harga <= 0: raise ValueError("nilai tidak positif")
        except ValueError as e:
            karantina.append({**baris, "alasan": str(e)}); continue
        bersih[int(baris["id"])] = {**baris, "total": jumlah*harga}
    with open(HERE/"bersih.csv","w",newline="") as f:
        w = csv.DictWriter(f, fieldnames=["id","tanggal","produk","jumlah","harga","total"])
        w.writeheader(); w.writerows(bersih[k] for k in sorted(bersih))
    with open(HERE/"karantina.csv","w",newline="") as f:
        w = csv.DictWriter(f, fieldnames=["id","tanggal","produk","jumlah","harga","alasan"])
        w.writeheader(); w.writerows(karantina)
    return len(bersih), len(karantina), sum(v["total"] for v in bersih.values())

hasil1 = pipeline(); isi1 = (HERE/"bersih.csv").read_text()
hasil2 = pipeline(); isi2 = (HERE/"bersih.csv").read_text()   # jalankan ulang
print("run1 bersih/karantina/total:", hasil1)
print("run2 bersih/karantina/total:", hasil2)
assert hasil1 == hasil2 == (8, 2, 120000+40000+50000+60000+25000+180000+80000+5000)
assert isi1 == isi2, "tidak idempotent"
print("504 OK idempotent, tanpa duplikasi")
