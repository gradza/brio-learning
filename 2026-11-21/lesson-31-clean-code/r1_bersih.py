"""SESUDAH refactor (versi bersih) — L31 Clean Code, Putaran 1.

Perubahan dari r1_kotor.py (perilaku SAMA, dibuktikan r1_test.py):
1. Nama jelas: `t` -> `hitung_total_belanja`, `x` -> `daftar_belanja`,
   `s` -> `subtotal` / `total_setelah_diskon`, `i` -> `harga, jumlah`.
2. Fungsi kecil satu tugas: hitung_subtotal, hitung_diskon,
   hitung_pajak, hitung_total_belanja (komposisi saja).
3. Angka ajaib diganti konstanta bernama: AMBANG_DISKON,
   FAKTOR_DISKON, TARIF_PPN.
"""

AMBANG_DISKON = 100_000      # diskon berlaku jika subtotal di atas ini
FAKTOR_DISKON = 0.9          # diskon 10% -> bayar 90% dari subtotal
TARIF_PPN = 0.11             # PPN 11%


def hitung_subtotal(daftar_belanja):
    """Jumlahkan harga * jumlah untuk tiap barang."""
    subtotal = 0
    for harga, jumlah in daftar_belanja:
        subtotal += harga * jumlah
    return subtotal


def hitung_diskon(subtotal):
    """Kembalikan total setelah diskon 10% jika di atas ambang, jika tidak utuh."""
    if subtotal > AMBANG_DISKON:
        return subtotal * FAKTOR_DISKON
    return subtotal


def hitung_pajak(total_setelah_diskon):
    """Kembalikan PPN 11% dari total setelah diskon."""
    return total_setelah_diskon * TARIF_PPN


def hitung_total_belanja(daftar_belanja):
    """Total akhir = (subtotal - diskon) + PPN."""
    subtotal = hitung_subtotal(daftar_belanja)
    total_setelah_diskon = hitung_diskon(subtotal)
    return total_setelah_diskon + hitung_pajak(total_setelah_diskon)


if __name__ == "__main__":
    belanja = [(50000, 2), (25000, 1), (10000, 3)]
    print("Subtotal:            Rp", hitung_subtotal(belanja))
    print("Setelah diskon:      Rp", hitung_diskon(hitung_subtotal(belanja)))
    print("Total (versi bersih): Rp", hitung_total_belanja(belanja))
