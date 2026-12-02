"""L26 Putaran 2 (reviewId 46) — Simulasi Python dari logika review2_tiket_wisata.dart.

Meniru Navigator Flutter dengan tumpukan (stack) halaman:
- `push_named(route, arguments)` = Navigator.pushNamed (data lewat arguments).
- `push_named_and_remove_until` = Navigator.pushNamedAndRemoveUntil.
- `pop` = Navigator.pop (tombol back).
Yang diverifikasi: routes terdaftar di MaterialApp, arguments diterima lengkap
di Detail (via ModalRoute.settings.arguments), total harga berubah sesuai
jumlah tiket, Pesanan diterima lengkap di Konfirmasi, dan tombol 'Selesai'
menghapus Detail + Konfirmasi dari tumpukan sehingga back tidak bisa kembali.

CATATAN JUJUR: ini simulasi logika, BUKAN eksekusi kode Dart.
Kode Dart di review2_tiket_wisata.dart tidak dikompilasi/dijalankan karena
Flutter/Dart tidak terpasang di VM ini.
"""

from dataclasses import dataclass


# --- Model data (cermin class Destinasi / Pesanan di Dart) ---
@dataclass(frozen=True)
class Destinasi:
    nama: str
    lokasi: str
    harga_tiket: int


SEMUA_DESTINASI = [
    Destinasi("Pantai Kuta", "Bali", 50000),
    Destinasi("Candi Borobudur", "Magelang, Jawa Tengah", 75000),
    Destinasi("Kawah Bromo", "Probolinggo, Jawa Timur", 100000),
    Destinasi("Raja Ampat", "Papua Barat Daya", 250000),
]


@dataclass(frozen=True)
class Pesanan:
    nama_destinasi: str
    jumlah_tiket: int
    total_harga: int


# --- Navigator tiruan ---
class NavigatorSim:
    """Meniru Navigator + routes MaterialApp."""

    ROUTES = {"/", "/detail", "/konfirmasi"}  # routes yang terdaftar

    def __init__(self):
        self.stack = []  # tiap entri: (nama_route, arguments)
        self.push_named("/", None)

    def push_named(self, route, arguments=None):
        assert route in self.ROUTES, f"route '{route}' TIDAK terdaftar!"
        self.stack.append((route, arguments))
        return self._tampilan()

    def push_named_and_remove_until(self, route, predicate):
        """Seperti pushNamedAndRemoveUntil: push route baru, lalu hapus
        semua route lama yang TIDAK memenuhi predicate. Dengan predicate
        yang selalu False, semua route lama dihapus."""
        assert route in self.ROUTES, f"route '{route}' TIDAK terdaftar!"
        self.stack = [(route, None)]
        return self._tampilan()

    def pop(self):
        """Seperti tombol back: pop hanya jika ada halaman di bawahnya."""
        if len(self.stack) > 1:
            self.stack.pop()
            return True
        return False

    def halaman_atas(self):
        return self.stack[-1]

    def _tampilan(self):
        return " > ".join(r for r, _ in self.stack)


# --- Halaman Detail tiruan (state jumlah tiket + total harga) ---
class DetailSim:
    def __init__(self, arguments):
        # Seperti ModalRoute.of(context)!.settings.arguments
        assert isinstance(arguments, Destinasi), "arguments Detail harus Destinasi"
        self.destinasi = arguments
        self.jumlah_tiket = 1

    @property
    def total_harga(self):
        return self.destinasi.harga_tiket * self.jumlah_tiket

    def tambah(self):
        self.jumlah_tiket += 1

    def kurang(self):
        if self.jumlah_tiket > 1:
            self.jumlah_tiket -= 1


def main():
    hasil = []
    nav = NavigatorSim()

    # S1: awal — Beranda di tumpukan, 4 destinasi terdaftar
    assert nav.stack == [("/", None)]
    assert len(SEMUA_DESTINASI) == 4
    print("Tumpukan awal:", nav._tampilan())
    hasil.append("S1 awal: tumpukan [Beranda], 4 destinasi: OK")

    # S2: klik "Kawah Bromo" -> pushNamed '/detail' dengan arguments lengkap
    bromo = SEMUA_DESTINASI[2]
    print("Navigasi:", nav.push_named("/detail", arguments=bromo))
    route, args = nav.halaman_atas()
    assert route == "/detail"
    detail = DetailSim(args)  # ModalRoute...settings.arguments
    assert detail.destinasi.nama == "Kawah Bromo"
    assert detail.destinasi.lokasi == "Probolinggo, Jawa Timur"
    assert detail.destinasi.harga_tiket == 100000
    assert detail.jumlah_tiket == 1 and detail.total_harga == 100000
    hasil.append("S2 Detail terima arguments lengkap (Bromo, Rp100.000): OK")

    # S3: jumlah tiket +2 -> 3 tiket, total berubah langsung jadi Rp300.000
    detail.tambah()
    detail.tambah()
    assert detail.jumlah_tiket == 3 and detail.total_harga == 300000
    print(f"Jumlah tiket {detail.jumlah_tiket}, total Rp{detail.total_harga}")
    hasil.append("S3 jumlah tiket 3 -> total Rp300.000: OK")

    # S4: jumlah tiket tidak boleh turun di bawah 1
    detail.kurang()
    detail.kurang()
    detail.kurang()  # sudah 1, tidak boleh jadi 0
    assert detail.jumlah_tiket == 1 and detail.total_harga == 100000
    hasil.append("S4 kurang sampai 1, tidak bisa di bawah 1: OK")

    # S5: pesan 2 tiket -> pushNamed '/konfirmasi' dengan Pesanan lengkap
    detail.tambah()
    assert detail.jumlah_tiket == 2 and detail.total_harga == 200000
    pesanan = Pesanan(detail.destinasi.nama, detail.jumlah_tiket, detail.total_harga)
    print("Navigasi:", nav.push_named("/konfirmasi", arguments=pesanan))
    route, args = nav.halaman_atas()
    assert route == "/konfirmasi"
    assert isinstance(args, Pesanan)
    assert args.nama_destinasi == "Kawah Bromo"
    assert args.jumlah_tiket == 2 and args.total_harga == 200000
    hasil.append("S5 Konfirmasi terima Pesanan lengkap (Bromo, 2 tiket, Rp200.000): OK")

    # S6: tombol 'Selesai' -> pushNamedAndRemoveUntil '/' -> tumpukan hanya Beranda
    print("Navigasi (Selesai):", nav.push_named_and_remove_until("/", lambda r: False))
    assert nav.stack == [("/", None)], nav.stack
    hasil.append("S6 Selesai: tumpukan hanya [Beranda], Detail+Konfirmasi terhapus: OK")

    # S7: back dari Beranda (akar) ditolak — pengguna tidak terjebak di halaman selesai
    assert nav.pop() is False
    assert nav.stack == [("/", None)]
    hasil.append("S7 back di Beranda ditolak, tumpukan tetap [Beranda]: OK")

    # S8: alur penuh kedua dengan destinasi lain (Raja Ampat, 4 tiket)
    raja = SEMUA_DESTINASI[3]
    nav.push_named("/detail", arguments=raja)
    detail2 = DetailSim(nav.halaman_atas()[1])
    for _ in range(3):
        detail2.tambah()
    assert detail2.jumlah_tiket == 4 and detail2.total_harga == 1000000
    pesanan2 = Pesanan(detail2.destinasi.nama, detail2.jumlah_tiket, detail2.total_harga)
    nav.push_named("/konfirmasi", arguments=pesanan2)
    assert nav.halaman_atas()[1].total_harga == 1000000
    nav.push_named_and_remove_until("/", lambda r: False)
    assert nav.stack == [("/", None)]
    hasil.append("S8 alur penuh Raja Ampat 4 tiket Rp1.000.000 lalu Selesai: OK")

    # S9: route yang tidak terdaftar ditolak (routes harus didaftarkan di MaterialApp)
    try:
        nav.push_named("/tidak-ada")
        raise AssertionError("route tak terdaftar seharusnya ditolak")
    except AssertionError as e:
        if "TIDAK terdaftar" not in str(e):
            raise
    hasil.append("S9 route tak terdaftar ditolak: OK")

    print()
    print("=== RINGKASAN SIMULASI L26 PUTARAN 2 ===")
    for h in hasil:
        print("PASS:", h)
    print(f"Tumpukan akhir: {nav._tampilan()}")
    print("SEMUA SIMULASI L26 PUTARAN 2 LULUS.")


if __name__ == "__main__":
    main()
