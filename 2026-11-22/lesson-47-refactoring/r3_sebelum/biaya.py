"""L47 Review 3 — SEBELUM refactoring: hitung_biaya_kirim yang panjang.
Tiga percabangan bersarang (berat bertingkat, jarak bertingkat, layanan),
angka ajaib (10000, 2000, 3000, 4000, 500, 400, 300, 0.9, 2) dan validasi
menempel di dalam fungsi yang sama. Characterization test (4 kasus) ditulis
DULU dan harus tetap hijau di setiap langkah refactoring.
"""


def hitung_biaya_kirim(berat, jarak, ekspres, member):
    if berat < 0 or jarak < 0:
        raise ValueError("Berat dan jarak tidak boleh negatif")
    if berat > 20:
        raise ValueError("Berat melebihi batas 20 kg")
    if jarak > 100:
        raise ValueError("Jarak melebihi batas 100 km")
    total = 10000
    if berat <= 5:
        total += berat * 2000
    elif berat <= 10:
        total += 5 * 2000 + (berat - 5) * 3000
    else:
        total += 5 * 2000 + 5 * 3000 + (berat - 10) * 4000
    if jarak <= 20:
        total += jarak * 500
    elif jarak <= 50:
        total += 20 * 500 + (jarak - 20) * 400
    else:
        total += 20 * 500 + 30 * 400 + (jarak - 50) * 300
    if ekspres:
        total *= 2
    if member:
        total *= 0.9
    return round(total)
