"""L47 Review 3 — Langkah 4 (FINAL): pisahkan penyesuaian layanan dari perhitungan inti.
Satu perubahan saja. Fungsi utama kini hanya: validasi -> tarif dasar+berat+jarak
-> terapkan layanan -> bulatkan. Perilaku tidak berubah.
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


def tarif_berat(berat):
    """Biaya tambahan berdasarkan berat (bertingkat)."""
    if berat <= BATAS_BERAT_RINGAN:
        return berat * PER_KG_RINGAN
    if berat <= BATAS_BERAT_SEDANG:
        return (BATAS_BERAT_RINGAN * PER_KG_RINGAN
                + (berat - BATAS_BERAT_RINGAN) * PER_KG_SEDANG)
    return (BATAS_BERAT_RINGAN * PER_KG_RINGAN
            + (BATAS_BERAT_SEDANG - BATAS_BERAT_RINGAN) * PER_KG_SEDANG
            + (berat - BATAS_BERAT_SEDANG) * PER_KG_BERAT)


def tarif_jarak(jarak):
    """Biaya tambahan berdasarkan jarak (bertingkat)."""
    if jarak <= BATAS_JARAK_DEKAT:
        return jarak * PER_KM_DEKAT
    if jarak <= BATAS_JARAK_SEDANG:
        return (BATAS_JARAK_DEKAT * PER_KM_DEKAT
                + (jarak - BATAS_JARAK_DEKAT) * PER_KM_SEDANG)
    return (BATAS_JARAK_DEKAT * PER_KM_DEKAT
            + (BATAS_JARAK_SEDANG - BATAS_JARAK_DEKAT) * PER_KM_SEDANG
            + (jarak - BATAS_JARAK_SEDANG) * PER_KM_JAUH)


def terapkan_layanan(total, ekspres, member):
    """Penyesuaian layanan: ekspres menggandakan, member mendapat diskon 10%."""
    if ekspres:
        total *= PENGALI_EKSPRES
    if member:
        total *= DISKON_MEMBER
    return total


def hitung_biaya_kirim(berat, jarak, ekspres, member):
    validasi(berat, jarak)
    total = TARIF_DASAR + tarif_berat(berat) + tarif_jarak(jarak)
    return round(terapkan_layanan(total, ekspres, member))
