"""488 r2: total_setelah_diskon sesuai aturan soal."""
def total_setelah_diskon(subtotal, kode_promo=None):
    if subtotal < 0:
        raise ValueError("subtotal tidak boleh negatif")
    if kode_promo not in (None, "MEMBER"):
        raise ValueError("kode promo tidak dikenal")
    persen = 0
    if subtotal >= 500_000: persen = 10
    elif subtotal >= 100_000: persen = 5
    if kode_promo == "MEMBER": persen += 5
    return round(subtotal * (100 - persen) / 100)
