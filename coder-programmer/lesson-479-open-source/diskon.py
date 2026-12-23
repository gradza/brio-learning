def persen_diskon(harga_awal, harga_akhir):
    if harga_awal == 0:
        return 0.0  # fix issue: hindari ZeroDivisionError
    return (harga_awal - harga_akhir) / harga_awal * 100
