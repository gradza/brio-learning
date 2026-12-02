"""L23 — Putaran 3 (reviewId 52): RekeningBank.

Aturan yang dijaga:
- saldo awal 0 dan tidak boleh negatif.
- setor(jumlah) hanya menerima jumlah positif.
- tarik(jumlah) menolak jumlah tidak positif atau melebihi saldo,
  mengembalikan False jika gagal (saldo tidak berubah).
- transfer(rekening_tujuan, jumlah) hanya berhasil jika penarikan
  berhasil, lalu menyetorkan jumlah itu ke rekening tujuan.
- Setiap transaksi yang berhasil dicatat di riwayat_transaksi.
"""

def rupiah(nilai):
    return "Rp" + f"{nilai:,}".replace(",", ".")


class RekeningBank:
    def __init__(self, pemilik, nomor_rekening, saldo=0):
        if saldo < 0:
            raise ValueError("Saldo awal tidak boleh negatif")
        self.pemilik = pemilik
        self.nomor_rekening = nomor_rekening
        self.saldo = saldo
        self.riwayat_transaksi = []

    def setor(self, jumlah):
        if jumlah <= 0:
            print(f"DITOLAK: setor {rupiah(jumlah)} ke {self.pemilik} "
                  f"— jumlah harus positif.")
            return False
        self.saldo += jumlah
        self.riwayat_transaksi.append(f"Setor {rupiah(jumlah)}")
        return True

    def tarik(self, jumlah):
        if jumlah <= 0:
            print(f"DITOLAK: tarik {rupiah(jumlah)} dari {self.pemilik} "
                  f"— jumlah harus positif.")
            return False
        if jumlah > self.saldo:
            print(f"DITOLAK: tarik {rupiah(jumlah)} dari {self.pemilik} "
                  f"— saldo tidak mencukupi ({rupiah(self.saldo)}).")
            return False
        self.saldo -= jumlah
        self.riwayat_transaksi.append(f"Tarik {rupiah(jumlah)}")
        return True

    def transfer(self, rekening_tujuan, jumlah):
        if self.tarik(jumlah):
            rekening_tujuan.setor(jumlah)
            # setor di atas sudah mencatat di riwayat tujuan; catat
            # sisi pengirim sebagai transfer, bukan sekadar tarik.
            self.riwayat_transaksi[-1] = (
                f"Transfer {rupiah(jumlah)} ke {rekening_tujuan.pemilik}"
            )
            rekening_tujuan.riwayat_transaksi[-1] = (
                f"Terima transfer {rupiah(jumlah)} dari {self.pemilik}"
            )
            return True
        print(f"DITOLAK: transfer {rupiah(jumlah)} dari {self.pemilik} "
              f"ke {rekening_tujuan.pemilik} — penarikan gagal.")
        return False

    def info(self):
        return (f"Rekening {self.nomor_rekening} milik {self.pemilik} "
                f"— saldo saat ini {rupiah(self.saldo)}.")


if __name__ == "__main__":
    ani = RekeningBank("Ani", "001-123456", 500000)
    budi = RekeningBank("Budi", "002-654321", 100000)

    print(ani.info())
    print(budi.info())
    print()

    # 1) Setor Rp50.000 ke Ani -> 550.000
    assert ani.setor(50000) is True
    assert ani.saldo == 550000, f"saldo Ani setelah setor: {ani.saldo}"

    # 2) Tarik Rp700.000 dari Ani -> harus DITOLAK, saldo tetap 550.000
    assert ani.tarik(700000) is False
    assert ani.saldo == 550000, f"saldo Ani berubah setelah tarik gagal: {ani.saldo}"
    # Tarik jumlah tidak positif juga harus ditolak
    assert ani.tarik(0) is False
    assert ani.tarik(-10000) is False
    assert ani.saldo == 550000

    # 3) Transfer Rp150.000 dari Ani ke Budi -> Ani 400.000, Budi 250.000
    assert ani.transfer(budi, 150000) is True
    assert ani.saldo == 400000, f"saldo akhir Ani: {ani.saldo}"
    assert budi.saldo == 250000, f"saldo akhir Budi: {budi.saldo}"

    print()
    print(ani.info())
    print("Riwayat Ani:", ani.riwayat_transaksi)
    print(budi.info())
    print("Riwayat Budi:", budi.riwayat_transaksi)
    print()
    print("SEMUA VERIFIKASI LOLOS: saldo akhir Ani Rp400.000, "
          "Budi Rp250.000; tarik Rp700.000 ditolak tanpa mengubah saldo.")
