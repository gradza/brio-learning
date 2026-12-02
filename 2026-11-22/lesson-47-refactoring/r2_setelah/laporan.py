"""L47 Review 2 — SETELAH refactoring: laporan menjadi wrapper tipis."""
from helper import hitung_total


def hitung_total_penjualan(transaksi, member):
    """Total laporan: diskon member + pajak 11%, TANPA pembulatan."""
    subtotal = sum(harga for _, harga in transaksi)
    return hitung_total(subtotal, member, bulatkan=False)
