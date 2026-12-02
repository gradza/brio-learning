"""L23 Putaran 2 (reviewId 45) — Sistem keranjang belanja toko online.

Class Produk menjaga harga dan stok tetap valid sejak object dibuat.
Class KeranjangBelanja menjaga stok dan total tetap konsisten:
- tambah_produk hanya mengurangi stok jika penambahan berhasil;
- hapus_produk mengembalikan stok produk yang dihapus;
- hitung_total menjumlahkan harga * jumlah semua item.
"""

class Produk:
    def __init__(self, nama, harga, stok):
        if harga <= 0:
            raise ValueError("Harga harus lebih dari 0")
        if stok < 0:
            raise ValueError("Stok tidak boleh negatif")
        self.nama = nama
        self.harga = harga
        self.stok = stok

    def info(self):
        return f"{self.nama} - Rp{self.harga} (stok: {self.stok})"


class KeranjangBelanja:
    def __init__(self):
        # Item berupa pasangan [produk, jumlah]
        self.items = []

    def tambah_produk(self, produk, jumlah):
        if jumlah <= 0:
            print(f"DITOLAK: jumlah {jumlah} untuk '{produk.nama}' tidak valid (harus > 0).")
            return False
        if jumlah > produk.stok:
            print(f"DITOLAK: jumlah {jumlah} melebihi stok '{produk.nama}' ({produk.stok}).")
            return False
        # Penambahan berhasil -> baru sekarang stok dikurangi.
        produk.stok -= jumlah
        for item in self.items:
            if item[0] is produk:
                item[1] += jumlah
                return True
        self.items.append([produk, jumlah])
        return True

    def hapus_produk(self, nama):
        for i, (produk, jumlah) in enumerate(self.items):
            if produk.nama == nama:
                produk.stok += jumlah  # kembalikan stok ke semula
                del self.items[i]
                print(f"Dihapus: {nama} x{jumlah} — stok dikembalikan ke {produk.stok}.")
                return True
        print(f"Tidak ditemukan di keranjang: {nama}")
        return False

    def hitung_total(self):
        return sum(produk.harga * jumlah for produk, jumlah in self.items)

    def tampilkan_isi(self):
        print("--- Isi Keranjang ---")
        if not self.items:
            print("(keranjang kosong)")
        for produk, jumlah in self.items:
            print(f"- {produk.nama} x{jumlah} @ Rp{produk.harga} = Rp{produk.harga * jumlah}")
        print(f"TOTAL: Rp{self.hitung_total()}")


def main():
    # Minimal 3 produk
    kopi = Produk("Kopi", 15000, 10)
    teh = Produk("Teh", 8000, 5)
    gula = Produk("Gula", 12000, 20)

    # Validasi __init__: harga <= 0 dan stok < 0 harus ditolak
    for deskripsi, kwargs in [
        ("harga 0", dict(nama="Rusak", harga=0, stok=5)),
        ("harga negatif", dict(nama="Rusak", harga=-1000, stok=5)),
        ("stok negatif", dict(nama="Rusak", harga=1000, stok=-1)),
    ]:
        try:
            Produk(**kwargs)
            print(f"GAGAL: Produk {deskripsi} seharusnya ditolak!")
        except ValueError as e:
            print(f"Validasi OK ({deskripsi} ditolak): {e}")

    print(kopi.info())
    print(teh.info())
    print(gula.info())

    keranjang = KeranjangBelanja()
    keranjang.tambah_produk(kopi, 2)   # 2 x 15000 = 30000, stok kopi 10 -> 8
    keranjang.tambah_produk(teh, 3)    # 3 x 8000  = 24000, stok teh 5 -> 2
    keranjang.tambah_produk(gula, 1)   # 1 x 12000 = 12000, stok gula 20 -> 19
    keranjang.tampilkan_isi()

    # Hitung manual: 30000 + 24000 + 12000 = 66000
    total = keranjang.hitung_total()
    print(f"Total terhitung: Rp{total} | Total manual: Rp66000 | Cocok: {total == 66000}")
    assert total == 66000, "Total tidak cocok dengan hitungan manual!"

    # Penolakan: jumlah melebihi stok (teh tinggal 2, minta 5)
    stok_teh_sebelum = teh.stok
    keranjang.tambah_produk(teh, 5)
    assert teh.stok == stok_teh_sebelum, "Stok berubah padahal penambahan ditolak!"
    assert keranjang.hitung_total() == 66000, "Total berubah padahal penambahan ditolak!"

    # Penolakan: jumlah negatif
    stok_kopi_sebelum = kopi.stok
    keranjang.tambah_produk(kopi, -1)
    assert kopi.stok == stok_kopi_sebelum, "Stok berubah padahal penambahan negatif ditolak!"
    assert keranjang.hitung_total() == 66000, "Total berubah padahal penambahan negatif ditolak!"
    print(f"Setelah penolakan: stok teh={teh.stok}, stok kopi={kopi.stok}, total=Rp{keranjang.hitung_total()} (tetap)")

    # Hapus satu produk lalu hitung ulang:
    # hapus Teh (3 x 8000 = 24000) -> total baru 66000 - 24000 = 42000; stok teh 2 -> 5
    keranjang.hapus_produk("Teh")
    keranjang.tampilkan_isi()
    total_baru = keranjang.hitung_total()
    print(f"Total setelah hapus Teh: Rp{total_baru} | Total manual: Rp42000 | Cocok: {total_baru == 42000}")
    assert total_baru == 42000, "Total setelah hapus tidak cocok!"
    assert teh.stok == 5, "Stok teh tidak kembali ke semula (5)!"
    print("SEMUA VERIFIKASI LOLOS: total manual cocok, penolakan tidak mengubah stok/total, hapus mengembalikan stok.")


if __name__ == "__main__":
    main()
