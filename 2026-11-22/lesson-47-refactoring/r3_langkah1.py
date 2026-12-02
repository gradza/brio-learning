"""L47 Review 3 — Langkah 1: ekstrak validasi ke fungsi sendiri.
Satu perubahan saja. Perilaku tidak berubah (test karakterisasi harus hijau).
"""


def validasi(berat, jarak):
    if berat < 0 or jarak < 0:
        raise ValueError("Berat dan jarak tidak boleh negatif")
    if berat > 20:
        raise ValueError("Berat melebihi batas 20 kg")
    if jarak > 100:
        raise ValueError("Jarak melebihi batas 100 km")


def hitung_biaya_kirim(berat, jarak, ekspres, member):
    validasi(berat, jarak)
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
