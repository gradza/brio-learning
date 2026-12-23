"""472 ETL idempoten: bersih + dedupe/upsert by email, jalankan 2x output identik."""
import csv, json
from pathlib import Path
d = Path(__file__).parent

def jalankan_etl(sumber, tujuan):
    tabel = {}
    if tujuan.exists():  # muat hasil sebelumnya -> upsert, bukan duplikat
        tabel = {r["email"]: r for r in json.loads(tujuan.read_text())}
    with open(sumber, newline="") as f:
        for baris in csv.DictReader(f):
            email = (baris["email"] or "").strip().lower()
            if not email:
                continue  # baris tanpa email dibuang
            tabel[email] = {"email": email, "nama": baris["nama"].strip(),
                            "total": int(baris["total"])}  # upsert: baris terakhir menang
    hasil = [tabel[k] for k in sorted(tabel)]
    tujuan.write_text(json.dumps(hasil, indent=2, sort_keys=True) + "\n")
    return hasil

out = d / "penjualan_bersih.json"
if out.exists():
    out.unlink()
pertama = jalankan_etl(d / "penjualan.csv", out)
isi1 = out.read_bytes()
kedua = jalankan_etl(d / "penjualan.csv", out)   # run ke-2 di atas output run ke-1
isi2 = out.read_bytes()
assert pertama == kedua and isi1 == isi2, "ETL harus idempoten: output run 1 == run 2"
assert [r["email"] for r in pertama] == ["[EMAIL-REDACTED]", "[EMAIL-REDACTED]", "[EMAIL-REDACTED]"]
assert pertama[0]["total"] == 150, "upsert: total terakhir untuk andi"
print(json.dumps(pertama, indent=2))
print("OK 472: 5 baris -> 3 email unik, run 2x byte-identik")
