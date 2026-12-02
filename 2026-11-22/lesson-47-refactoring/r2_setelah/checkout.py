"""L47 Review 2 — SETELAH refactoring: checkout menjadi wrapper tipis."""
from helper import hitung_total


def hitung_total_harga(items, member):
    """Total checkout: diskon member + pajak 11%, dibulatkan ke rupiah terdekat."""
    return hitung_total(sum(items), member, bulatkan=True)
