# Right-sizing + spot: hitung penghematan bulanan sederhana
def biaya_bulanan(jam_per_hari, tarif_per_jam, hari=30):
    return jam_per_hari*tarif_per_jam*hari
sebelum=biaya_bulanan(24,0.10)          # instance besar menyala terus
sesudah=biaya_bulanan(10,0.05)         # right-size + jadwal mati malam
batch_spot=biaya_bulanan(2,0.03)       # batch dapat diulang di spot
assert abs(sebelum-72.0)<1e-9 and abs(sesudah-15.0)<1e-9 and abs(batch_spot-1.8)<1e-9
print(f"PASS 636 biaya ${sebelum:.2f} -> ${sesudah+batch_spot:.2f}/bulan")
