"""L26 — Simulasi Python dari logika r1_navigasi.dart.

Meniru model tumpukan Navigator Flutter:
- push(halaman)  -> taruh halaman baru di atas tumpukan.
- pop()           -> ambil halaman teratas, kembali ke halaman sebelumnya.
- Data produk dikirim lewat konstruktor halaman tujuan (seperti Dart).
- Keranjang tinggal di Beranda (state induk) sehingga tidak hilang saat
  kembali dari Detail — sesuai catatan materi.

CATATAN JUJUR: ini simulasi logika, BUKAN eksekusi kode Dart.
Kode Dart di r1_navigasi.dart tidak dikompilasi/dijalankan karena
Flutter/Dart tidak terpasang di VM ini.
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class Produk:
    nama: str
    harga: int


DAFTAR_PRODUK = [
    Produk("Buku Python", 75000),
    Produk("Buku Flutter", 89000),
    Produk("Tas Laptop", 250000),
]


class Halaman:
    """Satu layar di tumpukan. `data` = data yang dikirim lewat konstruktor."""

    def __init__(self, nama, data=None):
        self.nama = nama
        self.data = data

    def __repr__(self):
        if isinstance(self.data, Produk):
            return f"{self.nama}({self.data.nama})"
        if isinstance(self.data, list):
            return f"{self.nama}({len(self.data)} item)"
        return self.nama


class NavigatorSim:
    """Meniru Navigator Flutter: tumpukan halaman (stack)."""

    def __init__(self):
        self.stack = [Halaman("Beranda")]

    def push(self, halaman):
        self.stack.append(halaman)
        return self._status(f"PUSH {halaman}")

    def pop(self):
        if len(self.stack) <= 1:
            return self._status("POP ditolak — sudah di halaman akar")
        keluar = self.stack.pop()
        return self._status(f"POP {keluar} -> kembali ke {self.teratas()}")

    def teratas(self):
        return self.stack[-1]

    def _status(self, aksi):
        tumpukan = " > ".join(str(h) for h in self.stack)
        print(f"{aksi:55s} | tumpukan: [{tumpukan}]")
        return tumpukan


class AplikasiTokoSim:
    """Meniru _HalamanBerandaState: keranjang + aksi navigasi."""

    def __init__(self):
        self.nav = NavigatorSim()
        self.keranjang = []

    def buka_detail(self, produk):
        return self.nav.push(Halaman("Detail", data=produk))

    def tambah_ke_keranjang_dan_kembali(self, produk):
        self.keranjang.append(produk)
        print(f"  + '{produk.nama}' masuk keranjang (isi: {[p.nama for p in self.keranjang]})")
        return self.nav.pop()

    def buka_keranjang(self):
        return self.nav.push(Halaman("Keranjang", data=list(self.keranjang)))

    def kembali(self):
        return self.nav.pop()

    def total_harga(self):
        return sum(p.harga for p in self.keranjang)


def main():
    app = AplikasiTokoSim()
    hasil = []

    # S1: awal di Beranda, tumpukan berisi 1 halaman.
    assert len(app.nav.stack) == 1 and app.nav.teratas().nama == "Beranda"
    hasil.append("S1 awal di Beranda, tumpukan [Beranda]: OK")

    # S2: buka Detail "Buku Flutter" — data diterima lewat konstruktor.
    app.buka_detail(DAFTAR_PRODUK[1])
    assert app.nav.teratas().nama == "Detail"
    assert app.nav.teratas().data.nama == "Buku Flutter"
    assert app.nav.teratas().data.harga == 89000
    hasil.append("S2 push Detail menerima data 'Buku Flutter' Rp89000: OK")

    # S3: tambah ke keranjang lalu pop -> kembali ke Beranda, keranjang terisi.
    app.tambah_ke_keranjang_dan_kembali(DAFTAR_PRODUK[1])
    assert app.nav.teratas().nama == "Beranda"
    assert app.keranjang == [DAFTAR_PRODUK[1]]
    hasil.append("S3 tambah ke keranjang + pop kembali ke Beranda: OK")

    # S4: buka Detail produk lain, lalu pop TANPA menambah -> keranjang tetap.
    app.buka_detail(DAFTAR_PRODUK[2])
    assert app.nav.teratas().data.nama == "Tas Laptop"
    app.kembali()
    assert app.nav.teratas().nama == "Beranda"
    assert app.keranjang == [DAFTAR_PRODUK[1]]
    hasil.append("S4 pop tanpa beli, keranjang tetap [Buku Flutter]: OK")

    # S5: buka Detail "Buku Python", tambah, lalu buka Keranjang dari Beranda.
    app.buka_detail(DAFTAR_PRODUK[0])
    app.tambah_ke_keranjang_dan_kembali(DAFTAR_PRODUK[0])
    app.buka_keranjang()
    assert app.nav.teratas().nama == "Keranjang"
    assert app.total_harga() == 89000 + 75000
    hasil.append("S5 keranjang 2 item, total Rp164000: OK")

    # S6: dari Keranjang pop -> Beranda; tombol kembali di Beranda (akar) ditolak.
    app.kembali()
    assert app.nav.teratas().nama == "Beranda"
    app.kembali()  # sudah di akar
    assert len(app.nav.stack) == 1 and app.nav.teratas().nama == "Beranda"
    hasil.append("S6 pop dari Keranjang ke Beranda; pop di akar ditolak: OK")

    # S7: alur lengkap — Detail lain -> kembali -> Detail lain -> kembali,
    #     tumpukan tidak pernah menumpuk sampah.
    app.buka_detail(DAFTAR_PRODUK[0])
    app.kembali()
    app.buka_detail(DAFTAR_PRODUK[2])
    app.kembali()
    assert [h.nama for h in app.nav.stack] == ["Beranda"]
    hasil.append("S7 alur buka-kembali berulang, tumpukan kembali bersih: OK")

    print()
    print("=== RINGKASAN SIMULASI L26 ===")
    for h in hasil:
        print("PASS:", h)
    print(f"Keranjang akhir: {[p.nama for p in app.keranjang]} (total Rp{app.total_harga()})")
    print("SEMUA SIMULASI L26 LULUS.")


if __name__ == "__main__":
    main()
