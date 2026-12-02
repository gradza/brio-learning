# Harga contoh (USD/jam & /GB-bulan) — ilustrasi ala tarif publik, bukan tagihan nyata
HARGA = {'kecil': 0.0116, 'sedang': 0.0464, 'besar': 0.1856}  # per jam
def biaya_vm(tipe, jam): return HARGA[tipe] * jam
def biaya_storage(gb, kelas='standar'):
    tarif = {'standar': 0.023, 'jarang': 0.0125, 'arsip': 0.004}[kelas]
    return gb * tarif
sebulan = 24 * 30
on_demand = biaya_vm('sedang', sebulan)
reserved = on_demand * 0.6  # reserved instance ~40% lebih murah
assert abs(on_demand - 33.41) < 0.01
assert abs(biaya_storage(100, 'standar') - 2.30) < 0.01
assert abs(biaya_storage(100, 'arsip') - 0.40) < 0.01
print(f'L59R1 VM sedang 720 jam: on-demand ${on_demand:.2f} vs reserved ${reserved:.2f} (hemat ${on_demand-reserved:.2f})')
print(f'L59R1 storage 100GB: standar $2.30 / jarang $1.25 / arsip $0.40 per bulan')
print('L59R1 PASS')
