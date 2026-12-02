"""L47 Review 3 — Langkah 2: ganti semua angka ajaib dengan konstanta bernama.
Satu perubahan saja (hanya penamaan). Perilaku tidak berubah.
"""

TARIF_DASAR = 10000
BATAS_BERAT = 20
BATAS_JARAK = 100
BATAS_BERAT_RINGAN = 5
BATAS_BERAT_SEDANG = 10
BATAS_JARAK_DEKAT = 20
BATAS_JARAK_SEDANG = 50
PER_KG_RINGAN = 2000
PER_KG_SEDANG = 3000
PER_KG_BERAT = 4000
PER_KM_DEKAT = 500
PER_KM_SEDANG = 400
PER_KM_JAUH = 300
PENGALI_EKSPRES = 2
DISKON_MEMBER = 0.9


def validasi(berat, jarak):
    if berat < 0 or jarak < 0:
        raise ValueError("Berat dan jarak tidak boleh negatif")
    if berat > BATAS_BERAT:
        raise ValueError(f"Berat melebihi batas {BATAS_BERAT} kg")
    if jarak > BATAS_JARAK:
        raise ValueError(f"Jarak melebihi batas {BATAS_JARAK} km")


def hitung_biaya_kirim(berat, jarak, ekspres, member):
    validasi(berat, jarak)
    total = TARIF_DASAR
    if berat <= BATAS_BERAT_RINGAN:
        total += berat * PER_KG_RINGAN
    elif berat <= BATAS_BERAT_SEDANG:
        total += (BATAS_BERAT_RINGAN * PER_KG_RINGAN
                  + (berat - BATAS_BERAT_RINGAN) * PER_KG_SEDANG)
    else:
        total += (BATAS_BERAT_RINGAN * PER_KG_RINGAN
                  + (BATAS_BERAT_SEDANG - BATAS_BERAT_RINGAN) * PER_KG_SEDANG
                  + (berat - BATAS_BERAT_SEDANG) * PER_KG_BERAT)
    if jarak <= BATAS_JARAK_DEKAT:
        total += jarak * PER_KM_DEKAT
    elif jarak <= BATAS_JARAK_SEDANG:
        total += (BATAS_JARAK_DEKAT * PER_KM_DEKAT
                  + (jarak - BATAS_JARAK_DEKAT) * PER_KM_SEDANG)
    else:
        total += (BATAS_JARAK_DEKAT * PER_KM_DEKAT
                  + (BATAS_JARAK_SEDANG - BATAS_JARAK_DEKAT) * PER_KM_SEDANG
                  + (jarak - BATAS_JARAK_SEDANG) * PER_KM_JAUH)
    if ekspres:
        total *= PENGALI_EKSPRES
    if member:
        total *= DISKON_MEMBER
    return round(total)
