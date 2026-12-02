"""Program pembayaran dengan Strategy — L32 Design Pattern, Putaran 1.

Tiga strategi diskon + satu strategi baru (DiskonMember, 20% untuk member).
Fungsi `bayar` TIDAK PERNAH diubah saat strategi baru ditambah:
ia hanya menerima strategi sebagai parameter dan memanggil .hitung(total).
Jalankan: python3 r1_strategy.py
"""


class TanpaDiskon:
    """Strategi 1: tidak ada diskon, bayar penuh."""

    def hitung(self, total):
        return total


class DiskonTetap:
    """Strategi 2: potongan tetap Rp10.000 (tidak boleh di bawah Rp0)."""

    POTONGAN_TETAP = 10_000

    def hitung(self, total):
        return max(0, total - self.POTONGAN_TETAP)


class DiskonPersen:
    """Strategi 3: diskon 10% dari total."""

    PERSEN_DISKON = 0.10

    def hitung(self, total):
        return total * (1 - self.PERSEN_DISKON)


class DiskonMember:
    """Strategi BARU (ditambah belakangan): diskon 20% untuk member.

    Ditambahkan TANPA mengubah fungsi bayar sama sekali — cukup
    membuat class baru dengan method hitung(total) yang sama.
    """

    PERSEN_DISKON_MEMBER = 0.20

    def hitung(self, total):
        return total * (1 - self.PERSEN_DISKON_MEMBER)


def bayar(total, strategi):
    """Hitung jumlah yang harus dibayar memakai strategi diskon apa pun.

    Fungsi ini stabil: menambah strategi baru tidak menyentuhnya.
    """
    return strategi.hitung(total)


if __name__ == "__main__":
    for total in (100_000, 50_000):
        print(f"Total belanja: Rp{total:,}")
        for nama, strategi in [
            ("Tanpa diskon", TanpaDiskon()),
            ("Diskon tetap Rp10.000", DiskonTetap()),
            ("Diskon 10%", DiskonPersen()),
            ("Diskon member 20% (BARU)", DiskonMember()),
        ]:
            print(f"  {nama:25} -> Rp{bayar(total, strategi):,.0f}")
        print()
