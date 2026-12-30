readme = open("README-proyek.md").read()
for bagian in ["Demo", "Arsitektur", "Cara menjalankan", "Pengujian", "Trade-off"]:
    assert bagian in readme, bagian
print("624 PASS README proyek memuat demo/arsitektur/cara jalan/pengujian/trade-off")
