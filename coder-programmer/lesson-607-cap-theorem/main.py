"""Simulasi partisi CAP: CP menolak tulis, AP menerima lalu konvergen (607).

Dua node A dan B. Saat partisi, keduanya tidak bisa berkomunikasi.
- CP (pembayaran/saldo): sisi minoritas menolak tulis demi konsistensi —
  lebih baik error daripada saldo dobel/negatif.
- AP (jumlah suka): kedua sisi menerima tulis; sesudah partisi sembuh,
  nilai digabung (konvergen) — angka suka sesaat beda tidak merugikan.
"""


class NodeCP:
    """Saldo: tulis hanya sah bila bisa konfirmasi ke mayoritas (quorum)."""

    def __init__(self, nama: str, saldo: int) -> None:
        self.nama, self.saldo = nama, saldo

    def tarik(self, jumlah: int, terhubung_ke_mayoritas: bool) -> bool:
        if not terhubung_ke_mayoritas:
            return False  # tolak: korbankan ketersediaan demi konsistensi
        if jumlah > self.saldo:
            return False
        self.saldo -= jumlah
        return True


class NodeAP:
    """Jumlah suka: selalu terima; gabung dengan penjumlahan saat sembuh."""

    def __init__(self, nama: str) -> None:
        self.nama, self.suka_lokal = nama, 0

    def suka(self) -> None:
        self.suka_lokal += 1  # selalu tersedia, walau partisi


def main() -> None:
    # --- CP saat partisi: A terisolasi dari mayoritas ---
    a_cp, b_cp = NodeCP("A", 100), NodeCP("B", 100)
    assert a_cp.tarik(80, terhubung_ke_mayoritas=False) is False
    assert b_cp.tarik(80, terhubung_ke_mayoritas=True) is True
    # Tanpa penolakan CP, A dan B sama-sama meloloskan 80 dari saldo 100
    # -> total keluar 160 > saldo. Penolakan mencegahnya.
    assert a_cp.saldo == 100 and b_cp.saldo == 20

    # --- AP saat partisi: kedua sisi menerima ---
    a_ap, b_ap = NodeAP("A"), NodeAP("B")
    for _ in range(3):
        a_ap.suka()
    for _ in range(5):
        b_ap.suka()
    assert (a_ap.suka_lokal, b_ap.suka_lokal) == (3, 5)  # sesaat tidak konsisten

    # Partisi sembuh: konvergensi dengan menggabungkan hitungan lokal.
    total = a_ap.suka_lokal + b_ap.suka_lokal
    a_ap.suka_lokal = b_ap.suka_lokal = total
    assert a_ap.suka_lokal == b_ap.suka_lokal == 8  # akhirnya konsisten

    print("PASS lesson-607: CP menolak tulis di sisi terisolasi (saldo utuh "
          "100, mayoritas 20); AP menerima 3+5 suka saat partisi lalu "
          "konvergen ke 8 di kedua node")


if __name__ == "__main__":
    main()
