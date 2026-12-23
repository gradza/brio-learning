"""Ongkos kirim berdasarkan berat (kg)."""

def ongkos_kirim(berat_kg):
    if berat_kg < 0:
        raise ValueError("berat tidak boleh negatif")
    if berat_kg == 0:
        return 0
    if berat_kg <= 1:
        return 9000
    if berat_kg <= 5:
        return 18000
    return 18000 + int((berat_kg - 5 + 0.999) // 1) * 4000
