"""L47 Review 2 — SEBELUM refactoring: duplikat logika hitung total di laporan.
Sama dengan checkout.py, tapi TIDAK membulatkan (mengembalikan float) — perbedaan
halus ini yang harus dijaga saat refactoring.
"""


def hitung_total_penjualan(transaksi, member):
    """transaksi: list (nama, harga). Total laporan: diskon member 10% bila
    subtotal >= 100000, lalu pajak 11%, TANPA pembulatan."""
    subtotal = sum(harga for _, harga in transaksi)
    if subtotal < 0:
        raise ValueError("Subtotal tidak boleh negatif")
    diskon = subtotal * 0.1 if (member and subtotal >= 100000) else 0
    setelah_diskon = subtotal - diskon
    pajak = setelah_diskon * 0.11
    total = setelah_diskon + pajak
    return total
