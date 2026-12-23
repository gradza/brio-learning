"""508: inventaris cloud fiktif 8 sumber daya, 3 peluang hemat + risiko."""
import pathlib
HERE = pathlib.Path(__file__).parent
# nama, biaya/bln, pemakaian %, pemilik, lingkungan
inv = [
 ("api-prod-1",240,45,"backend","prod"), ("api-prod-2",240,40,"backend","prod"),
 ("worker-batch",200,8,"data","prod"), ("db-prod",320,65,"backend","prod"),
 ("snapshot-lama",64,0,"platform","prod"), ("staging-1",120,5,"qa","staging"),
 ("cache-prod",90,55,"backend","prod"), ("log-archive",45,20,"platform","prod"),
]
total = sum(x[1] for x in inv)
peluang = [
 ("worker-batch hanya 02.00-04.00: jadwalkan mati di luar jam itu",
  200*(1-2/24), "batch telat bila jadwal berubah; beri buffer + alert"),
 ("snapshot-lama retensi lewat: arsipkan/hapus sesuai kebijakan 90 hari",
  64*0.75, "kehilangan titik pemulihan lama; pastikan backup terverifikasi"),
 ("staging-1 pemakaian 5%: matikan malam/weekend",
  120*0.6, "QA pagi hari menunggu startup; otomatiskan nyala terjadwal"),
]
baris = ["# 508 inventaris cloud (fiktif)", "",
         "| Sumber daya | $/bln | Pakai % | Pemilik | Lingkungan |",
         "|---|---:|---:|---|---|"]
for nama, biaya, pakai, pemilik, ling in inv:
    baris.append(f"| {nama} | {biaya} | {pakai} | {pemilik} | {ling} |")
baris += ["", f"Total ${total}/bln. Tagging per pemilik+lingkungan + budget alert dulu.", ""]
hemat = 0
for tindakan, nilai, risiko in peluang:
    hemat += nilai
    baris.append(f"- Hemat ${nilai:.2f}/bln: {tindakan}. Risiko: {risiko}.")
    print(f"hemat ${nilai:.2f}: {tindakan}")
print(f"total ${total}/bln, peluang hemat ${hemat:.2f}/bln ({hemat/total:.1%})")
assert len(inv) == 8 and len(peluang) == 3 and hemat > 300
(HERE/"inventaris.md").write_text("\n".join(baris)+"\n")
print("508 OK")
