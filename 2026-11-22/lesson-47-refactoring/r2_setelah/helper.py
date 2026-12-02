"""L47 Review 2 — SETELAH refactoring: SATU fungsi helper dengan konstanta bernama.
Angka ajaib 0.1 / 0.11 / 100000 diganti konstanta. Perbedaan pembulatan antara
checkout dan laporan TIDAK dihapus diam-diam — dijadikan parameter eksplisit
`bulatkan` supaya perilaku lama tetap terjaga dan terlihat di kode.
"""

DISKON_MEMBER = 0.1       # diskon 10% untuk member
BATAS_DISKON = 100000     # diskon hanya bila subtotal >= Rp100.000
PAJAK = 0.11              # pajak 11%


def hitung_total(subtotal, member, bulatkan):
    """Satu-satunya tempat logika diskon+pajak tinggal. `bulatkan=True` untuk
    checkout (rupiah bulat), `bulatkan=False` untuk laporan (presisi penuh)."""
    if subtotal < 0:
        raise ValueError("Subtotal tidak boleh negatif")
    diskon = subtotal * DISKON_MEMBER if (member and subtotal >= BATAS_DISKON) else 0
    setelah_diskon = subtotal - diskon
    pajak = setelah_diskon * PAJAK
    total = setelah_diskon + pajak
    return round(total) if bulatkan else total
