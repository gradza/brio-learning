"""ETL Jakarta (DD/MM/YYYY, Rp) + Bandung (ISO, desimal): karantina, dedup, idempoten."""
import csv, re
from datetime import datetime
from pathlib import Path
D = Path(__file__).parent

def tulis_sumber():
    j = [["id_transaksi","tgl_transaksi","nama_produk","qty","harga"]]
    for i in range(1, 9):
        j.append([f"J{i:02d}", f"{i:02d}/01/2026", f"  Produk {i} ", 1, f"Rp{10000*i:,}".replace(",", ".")])
    j[2][3] = 0                      # qty 0 -> karantina
    j[3][4] = ""                     # harga kosong -> karantina
    b = [["transaction_id","transaction_date","product_name","quantity","price"]]
    for i in range(1, 9):
        b.append([f"B{i:02d}", f"2026-02-{i:02d}", f"Item {i}", 2, 20000.0*i])
    b[1] = ["J01", "2026-03-01", "Produk 1 Revisi", 3, 99000.0]  # duplikat id, kemunculan terakhir menang
    b[2][1] = "2026-13-40"           # tanggal invalid -> karantina
    for nama, baris in (("jakarta.csv", j), ("bandung.csv", b)):
        with open(D/nama, "w", newline="") as f: csv.writer(f).writerows(baris)

def extract():
    masuk = []
    for r in csv.DictReader(open(D/"jakarta.csv")):
        masuk.append({"id": r["id_transaksi"], "tgl": r["tgl_transaksi"], "fmt": "%d/%m/%Y",
                      "produk": r["nama_produk"], "qty": r["qty"], "harga": r["harga"], "cabang": "Jakarta"})
    for r in csv.DictReader(open(D/"bandung.csv")):
        masuk.append({"id": r["transaction_id"], "tgl": r["transaction_date"], "fmt": "%Y-%m-%d",
                      "produk": r["product_name"], "qty": r["quantity"], "harga": r["price"], "cabang": "Bandung"})
    return masuk

def transform(masuk):
    bersih, karantina, duplikat = {}, [], 0
    for r in masuk:
        alasan = []
        try: tanggal = datetime.strptime(r["tgl"], r["fmt"]).date()
        except ValueError: tanggal = None; alasan.append("tanggal tidak valid")
        harga_teks = re.sub(r"[^0-9.]", "", str(r["harga"]).replace(".", "") if "Rp" in str(r["harga"]) else str(r["harga"]))
        try: harga = float(harga_teks)
        except ValueError: harga = 0; alasan.append("harga kosong/tak valid")
        jumlah = int(r["qty"])
        if jumlah <= 0: alasan.append("qty<=0")
        if harga <= 0 and "harga kosong/tak valid" not in alasan: alasan.append("harga<=0")
        if alasan:
            karantina.append({**r, "alasan_penolakan": ";".join(alasan)}); continue
        if r["id"] in bersih: duplikat += 1
        bersih[r["id"]] = {"id_transaksi": r["id"], "tanggal": tanggal.isoformat(),
            "produk": r["produk"].strip().lower(), "jumlah": jumlah,
            "harga_satuan": int(harga), "cabang": r["cabang"], "total": int(harga)*jumlah}
    return sorted(bersih.values(), key=lambda x: (x["tanggal"], x["id_transaksi"])), karantina, duplikat

def load(bersih, karantina):
    with open(D/"data_bersih.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(bersih[0])); w.writeheader(); w.writerows(bersih)
    with open(D/"karantina.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(karantina[0])); w.writeheader(); w.writerows(karantina)

def jalankan():
    masuk = extract()
    bersih, karantina, duplikat = transform(masuk)
    load(bersih, karantina)
    total = sum(r["total"] for r in bersih)
    print(f"masuk {len(masuk)} (Jakarta 8 + Bandung 8), valid {len(bersih)}, karantina {len(karantina)}, duplikat dibuang {duplikat}, pendapatan {total}")
    assert len(masuk) == len(bersih) + len(karantina) + duplikat, "rekonsiliasi gagal"
    return len(bersih), total

if __name__ == "__main__":
    tulis_sumber()
    run1, run2 = jalankan(), jalankan()
    assert run1 == run2, "tidak idempoten"
    print("136-r3 OK idempoten, rekonsiliasi masuk=valid+karantina+duplikat, karantina beralasan")
