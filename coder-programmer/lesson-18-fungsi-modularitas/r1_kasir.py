"""L18 Ronde 1 — Fungsi dan Modularitas Kode.
Program kasir sederhana yang dipecah menjadi fungsi-fungsi kecil,
masing-masing satu tugas, dan dipanggil dari fungsi utama (main).

Fungsi:
  - hitung_subtotal(harga, jumlah) -> subtotal tanpa diskon
  - hitung_diskon(subtotal, diskon_persen) -> besar potongan diskon
  - hitung_total(harga, jumlah, diskon_persen) -> total setelah diskon
  - tampilkan_struk(nama, harga, jumlah, diskon_persen, total) -> cetak struk

Jalankan: python3 r1_kasir.py
"""

# Konstanta bernama, bukan angka ajaib.
DISKON_MEMBER_PERSEN = 10


def hitung_subtotal(harga: float, jumlah: int) -> float:
    """Satu tugas: harga satuan x jumlah barang."""
    return harga * jumlah


def hitung_diskon(subtotal: float, diskon_persen: float = 0) -> float:
    """Satu tugas: besar potongan dari subtotal."""
    return subtotal * diskon_persen / 100


def hitung_total(harga: float, jumlah: int, diskon_persen: float = 0) -> float:
    """Gabungkan dua fungsi kecil: subtotal dikurangi diskon."""
    subtotal = hitung_subtotal(harga, jumlah)
    diskon = hitung_diskon(subtotal, diskon_persen)
    return subtotal - diskon


def tampilkan_struk(nama: str, harga: float, jumlah: int,
                    diskon_persen: float, total: float) -> None:
    """Satu tugas: hanya mencetak struk, tanpa menghitung apa pun."""
    subtotal = hitung_subtotal(harga, jumlah)
    diskon = hitung_diskon(subtotal, diskon_persen)
    print(f"--- Struk: {nama} ---")
    print(f"Harga satuan : Rp{harga:,.0f}")
    print(f"Jumlah       : {jumlah}")
    print(f"Subtotal     : Rp{subtotal:,.0f}")
    print(f"Diskon {diskon_persen:g}%   : Rp{diskon:,.0f}")
    print(f"TOTAL        : Rp{total:,.0f}")
    print()


def proses_transaksi(nama: str, harga: float, jumlah: int,
                     diskon_persen: float = 0) -> float:
    """Satu transaksi: hitung total lalu tampilkan struk, kembalikan totalnya."""
    total = hitung_total(harga, jumlah, diskon_persen)
    tampilkan_struk(nama, harga, jumlah, diskon_persen, total)
    return total


def main() -> None:
    # Transaksi 1: Buku, 2 pcs @ Rp50.000, diskon member 10%
    total1 = proses_transaksi("Buku", 50000, 2, DISKON_MEMBER_PERSEN)

    # Transaksi 2: Pensil, 5 pcs @ Rp5.000, tanpa diskon
    total2 = proses_transaksi("Pensil", 5000, 5)

    print(f"Total seluruh transaksi: Rp{total1 + total2:,.0f}")


if __name__ == "__main__":
    main()
