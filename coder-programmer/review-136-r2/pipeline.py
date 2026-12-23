"""Pipeline ETL idempoten dua toko: extract -> transform -> load + karantina."""
import csv, re
from datetime import datetime
from pathlib import Path
D = Path(__file__).parent

def tulis_sumber():
    a = [["id_transaksi","tanggal","produk","harga","jumlah"]]
    for i in range(1, 13):
        a.append([f"A{i:02d}", f"2026-01-{i:02d}", f" produk {i} ", 10000*i, 1])
    a[1][3] = "Rp150.000"          # harga teks
    a[2][4] = -1                    # jumlah negatif -> karantina
    a[3][2] = ""                    # produk kosong -> karantina
    a[4][1] = "2024-05-01"          # tanggal luar rentang -> karantina
    b = [["transaction_id","date","item","price_rp","qty"]]
    for i in range(1, 13):
        b.append([f"B{i:02d}", f"2026-02-{i:02d}", f"item {i}", 20000*i, 2])
    b[1] = ["A05", "2026-03-01", "produk 5 revisi", "Rp99.000", 3]  # konflik: versi B menang
    b[2] = ["A06", "2026-03-02", "produk 6 revisi", 88000, 2]       # konflik kedua
    for nama, baris in (("toko_a.csv", a), ("toko_b.csv", b)):
        with open(D/nama, "w", newline="") as f: csv.writer(f).writerows(baris)

def extract():
    hasil = []
    for nama, peta, sumber in (
        ("toko_a.csv", dict(id_transaksi="id_transaksi", tanggal="tanggal", produk="produk", harga="harga", jumlah="jumlah"), "toko_a"),
        ("toko_b.csv", dict(id_transaksi="transaction_id", tanggal="date", produk="item", harga="price_rp", jumlah="qty"), "toko_b")):
        for r in csv.DictReader(open(D/nama)):
            hasil.append({k: r[v] for k, v in peta.items()} | {"sumber": sumber})
    return hasil

def transform(baris):
    bersih, karantina = {}, []
    for r in baris:  # toko_b dibaca terakhir -> menang konflik (upsert per id)
        alasan = []
        harga = int(re.sub(r"[^0-9]", "", str(r["harga"])) or 0)
        jumlah = int(r["jumlah"]); produk = str(r["produk"]).strip().title()
        try: tanggal = datetime.strptime(r["tanggal"], "%Y-%m-%d")
        except ValueError: tanggal = None; alasan.append("tanggal tak valid")
        if jumlah <= 0: alasan.append("jumlah<=0")
        if harga <= 0: alasan.append("harga<=0")
        if not produk: alasan.append("produk kosong")
        if tanggal and not (2025 <= tanggal.year <= 2026): alasan.append("tanggal luar 2025-2026")
        if alasan:
            karantina.append({**r, "alasan_ditolak": ";".join(alasan)})
        else:
            bersih[r["id_transaksi"]] = {"id_transaksi": r["id_transaksi"],
                "tanggal": tanggal.date().isoformat(), "produk": produk,
                "harga": harga, "jumlah": jumlah, "total": harga*jumlah, "sumber": r["sumber"]}
    return sorted(bersih.values(), key=lambda x: x["tanggal"]), karantina

def load(bersih, karantina):
    with open(D/"penjualan_bersih.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(bersih[0])); w.writeheader(); w.writerows(bersih)
    with open(D/"data_karantina.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(karantina[0])); w.writeheader(); w.writerows(karantina)

def jalankan():
    bersih, karantina = transform(extract())
    load(bersih, karantina)
    return len(bersih), sum(r["total"] for r in bersih), len(karantina)

if __name__ == "__main__":
    tulis_sumber()
    run1 = jalankan(); run2 = jalankan()
    print("run1 (baris,total,karantina):", run1)
    print("run2 (baris,total,karantina):", run2)
    assert run1 == run2, "tidak idempoten"
    bersih = list(csv.DictReader(open(D/"penjualan_bersih.csv")))
    ids = [r["id_transaksi"] for r in bersih]
    assert len(ids) == len(set(ids)), "id duplikat"
    assert all(all(r[k] for k in ("id_transaksi","tanggal","produk")) for r in bersih)
    assert all(int(r["total"]) > 0 for r in bersih)
    a05 = next(r for r in bersih if r["id_transaksi"] == "A05")
    assert a05["sumber"] == "toko_b" and a05["harga"] == "99000"
    print("136-r2 OK idempoten 2 run identik, konflik dimenangkan toko_b, karantina beralasan")
