"""L47 Review 2 — SEBELUM refactoring: logika hitung total TERDUPLIKASI.
checkout.py (modul checkout) dan laporan.py (modul laporan) sama-sama menghitung
diskon member + pajak, tapi ditulis dua kali dengan angka ajaib 0.1 dan 0.11.
PERBEDAAN HALUS yang hampir hilang: checkout membulatkan total (round),
laporan TIDAK membulatkan. Characterization test (r2_test_karakterisasi.py)
menjepit perilaku keduanya SEBELUM refactoring.
"""


def hitung_total_harga(items, member):
    """items: list harga (int). Total checkout: diskon member 10% bila subtotal
    >= 100000, lalu pajak 11%, dibulatkan ke rupiah terdekat."""
    subtotal = sum(items)
    if subtotal < 0:
        raise ValueError("Subtotal tidak boleh negatif")
    diskon = subtotal * 0.1 if (member and subtotal >= 100000) else 0
    setelah_diskon = subtotal - diskon
    pajak = setelah_diskon * 0.11
    total = setelah_diskon + pajak
    return round(total)
