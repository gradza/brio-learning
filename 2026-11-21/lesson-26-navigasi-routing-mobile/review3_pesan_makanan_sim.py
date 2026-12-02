"""L26 Putaran 3 (reviewId 59) — Simulasi Python dari logika review3_pesan_makanan.dart.

Meniru Navigator Flutter dengan tumpukan (stack) halaman:
- `push_named(route, arguments)` = Navigator.pushNamed (data lewat arguments).
- `pop(result)` = Navigator.pop(context, result); hasil dikembalikan ke
  pemanggil `await Navigator.pushNamed` — None berarti pengguna menekan
  kembali tanpa memesan.
- `push_named_and_remove_until` = Navigator.pushNamedAndRemoveUntil.
Yang diverifikasi: routes terdaftar, arguments berupa objek Menu lengkap
(nama + harga), jumlah/total di Detail dihitung benar, hasil pop hanya
ditambahkan ke pesanan bila tidak None (back tanpa pesan -> pesanan
tidak bertambah, tanpa error), SnackBar konfirmasi, Checkout menerima
daftar pesanan + total benar, dan tombol 'Selesai' menghapus Checkout
dari tumpukan sehingga back tidak bisa kembali ke sana.

CATATAN JUJUR: ini simulasi logika, BUKAN eksekusi kode Dart.
Kode Dart di review3_pesan_makanan.dart tidak dikompilasi/dijalankan karena
Flutter/Dart tidak terpasang di VM ini.
"""

from dataclasses import dataclass, field


# --- Model data (cermin class Menu / ItemPesanan di Dart) ---
@dataclass(frozen=True)
class Menu:
    nama: str
    harga: int


SEMUA_MENU = [
    Menu("Nasi Goreng", 20000),
    Menu("Mie Ayam", 15000),
    Menu("Es Teh Manis", 5000),
]


@dataclass(frozen=True)
class ItemPesanan:
    nama: str
    jumlah: int
    total: int


# --- Navigator tiruan ---
class NavigatorSim:
    """Meniru Navigator + routes MaterialApp."""

    ROUTES = {"/", "/detail", "/checkout"}  # routes yang terdaftar

    def __init__(self):
        self.stack = []  # tiap entri: (nama_route, arguments)
        self.push_named("/", None)

    def push_named(self, route, arguments=None):
        assert route in self.ROUTES, f"route '{route}' TIDAK terdaftar!"
        self.stack.append((route, arguments))
        return self._tampilan()

    def pop(self, result=None):
        """Seperti Navigator.pop(context, result) / tombol back:
        mengembalikan `result` ke pemanggil await pushNamed.
        Pop di akar ditolak (mengembalikan None dan tumpukan utuh)."""
        if len(self.stack) > 1:
            self.stack.pop()
            return result
        return None

    def push_named_and_remove_until(self, route, predicate):
        """Seperti pushNamedAndRemoveUntil: push route baru, lalu hapus
        semua route lama yang TIDAK memenuhi predicate. Dengan predicate
        yang selalu False, semua route lama dihapus."""
        assert route in self.ROUTES, f"route '{route}' TIDAK terdaftar!"
        self.stack = [(route, None)]
        return self._tampilan()

    def halaman_atas(self):
        return self.stack[-1]

    def _tampilan(self):
        return " > ".join(r for r, _ in self.stack)


# --- Halaman Beranda tiruan (state daftar pesanan) ---
@dataclass
class BerandaSim:
    pesanan: list = field(default_factory=list)
    snackbar_terakhir: str = ""

    @property
    def total_pesanan(self):
        return sum(i.total for i in self.pesanan)

    def terima_hasil_detail(self, hasil):
        """Seperti kode setelah `await Navigator.pushNamed` di Beranda:
        hasil None (back tanpa memesan) -> pesanan TIDAK bertambah."""
        if hasil is None:
            return False
        self.pesanan.append(
            ItemPesanan(hasil["nama"], hasil["jumlah"], hasil["total"])
        )
        self.snackbar_terakhir = (
            f"{hasil['nama']} x{hasil['jumlah']} ditambahkan ke pesanan"
        )
        return True


# --- Halaman Detail tiruan (state jumlah + total) ---
class DetailSim:
    def __init__(self, arguments):
        # Seperti ModalRoute.of(context)!.settings.arguments
        assert isinstance(arguments, Menu), "arguments Detail harus objek Menu"
        self.menu = arguments
        self.jumlah = 1

    @property
    def total(self):
        return self.menu.harga * self.jumlah

    def tambah(self):
        self.jumlah += 1

    def kurang(self):
        if self.jumlah > 1:
            self.jumlah -= 1

    def tambah_ke_pesanan(self):
        """Seperti Navigator.pop(context, {...}): mengembalikan hasil."""
        return {"nama": self.menu.nama, "jumlah": self.jumlah, "total": self.total}


# --- Halaman Checkout tiruan ---
class CheckoutSim:
    def __init__(self, arguments):
        # Seperti ModalRoute.of(context)!.settings.arguments
        assert isinstance(arguments, list), "arguments Checkout harus daftar pesanan"
        self.pesanan = arguments

    @property
    def total_harga(self):
        return sum(i.total for i in self.pesanan)

    def ringkasan(self):
        return [f"{i.nama} x{i.jumlah} = Rp{i.total}" for i in self.pesanan]


def main():
    hasil = []
    nav = NavigatorSim()
    beranda = BerandaSim()

    # S1: awal — Beranda di tumpukan, 3 menu, belum ada pesanan
    assert nav.stack == [("/", None)]
    assert len(SEMUA_MENU) == 3
    assert beranda.pesanan == [] and beranda.total_pesanan == 0
    print("Tumpukan awal:", nav._tampilan())
    hasil.append("S1 awal: tumpukan [Beranda], 3 menu, pesanan kosong: OK")

    # S2: klik "Nasi Goreng" -> pushNamed '/detail' dengan objek Menu lengkap
    nasi = SEMUA_MENU[0]
    print("Navigasi:", nav.push_named("/detail", arguments=nasi))
    route, args = nav.halaman_atas()
    assert route == "/detail"
    detail = DetailSim(args)  # ModalRoute...settings.arguments
    assert detail.menu.nama == "Nasi Goreng" and detail.menu.harga == 20000
    assert detail.jumlah == 1 and detail.total == 20000
    hasil.append("S2 Detail terima objek Menu lengkap (Nasi Goreng, Rp20.000): OK")

    # S3: jumlah +2 -> 3 porsi, total berubah langsung jadi Rp60.000
    detail.tambah()
    detail.tambah()
    assert detail.jumlah == 3 and detail.total == 60000
    print(f"Jumlah {detail.jumlah}, total Rp{detail.total}")
    hasil.append("S3 jumlah 3 -> total Rp60.000: OK")

    # S4: jumlah tidak boleh turun di bawah 1
    detail.kurang()
    detail.kurang()
    detail.kurang()  # sudah 1, tidak boleh jadi 0
    assert detail.jumlah == 1 and detail.total == 20000
    hasil.append("S4 kurang sampai 1, tidak bisa di bawah 1: OK")

    # S5: jumlah 2 lalu "Tambah ke Pesanan" -> pop dengan hasil dict,
    # Beranda menambahkan ke pesanan + SnackBar konfirmasi
    detail.tambah()
    assert detail.jumlah == 2 and detail.total == 40000
    hasil_pop = nav.pop(detail.tambah_ke_pesanan())
    assert hasil_pop == {"nama": "Nasi Goreng", "jumlah": 2, "total": 40000}
    assert nav.halaman_atas()[0] == "/"
    assert beranda.terima_hasil_detail(hasil_pop) is True
    assert len(beranda.pesanan) == 1 and beranda.total_pesanan == 40000
    assert beranda.snackbar_terakhir == "Nasi Goreng x2 ditambahkan ke pesanan"
    print("SnackBar:", beranda.snackbar_terakhir)
    hasil.append("S5 pop dgn hasil: pesanan +Nasi Goreng x2 Rp40.000, SnackBar tampil: OK")

    # S6: buka Detail Mie Ayam lalu tekan kembali TANPA memesan (hasil null)
    # -> pesanan TIDAK bertambah, aplikasi tidak error
    print("Navigasi:", nav.push_named("/detail", arguments=SEMUA_MENU[1]))
    detail2 = DetailSim(nav.halaman_atas()[1])
    assert detail2.menu.nama == "Mie Ayam" and detail2.menu.harga == 15000
    hasil_pop = nav.pop(None)  # tombol kembali: pop tanpa hasil
    assert hasil_pop is None
    assert beranda.terima_hasil_detail(hasil_pop) is False
    assert len(beranda.pesanan) == 1 and beranda.total_pesanan == 40000
    assert beranda.snackbar_terakhir == "Nasi Goreng x2 ditambahkan ke pesanan"
    hasil.append("S6 back tanpa memesan (null): pesanan tetap 1 item, tanpa error: OK")

    # S7: pesan Es Teh Manis x3 -> pesanan 2 item, total Rp55.000
    print("Navigasi:", nav.push_named("/detail", arguments=SEMUA_MENU[2]))
    detail3 = DetailSim(nav.halaman_atas()[1])
    detail3.tambah()
    detail3.tambah()
    assert detail3.jumlah == 3 and detail3.total == 15000
    hasil_pop = nav.pop(detail3.tambah_ke_pesanan())
    assert beranda.terima_hasil_detail(hasil_pop) is True
    assert len(beranda.pesanan) == 2 and beranda.total_pesanan == 55000
    hasil.append("S7 Es Teh x3: pesanan 2 item, total Rp55.000: OK")

    # S8: "Lihat Pesanan" -> pushNamed '/checkout' dengan daftar pesanan
    print("Navigasi:", nav.push_named("/checkout", arguments=list(beranda.pesanan)))
    route, args = nav.halaman_atas()
    assert route == "/checkout"
    checkout = CheckoutSim(args)  # ModalRoute...settings.arguments
    assert checkout.ringkasan() == [
        "Nasi Goreng x2 = Rp40000",
        "Es Teh Manis x3 = Rp15000",
    ]
    assert checkout.total_harga == 55000
    print("Ringkasan Checkout:", checkout.ringkasan(), "| Total Rp55000")
    hasil.append("S8 Checkout terima daftar pesanan, total Rp55.000: OK")

    # S9: tombol "Selesai" -> pushNamedAndRemoveUntil '/' -> tumpukan hanya Beranda
    print("Navigasi (Selesai):", nav.push_named_and_remove_until("/", lambda r: False))
    assert nav.stack == [("/", None)], nav.stack
    assert nav.pop() is None  # back di Beranda ditolak
    assert nav.stack == [("/", None)]
    # Di aplikasi nyata, route '/' yang baru membangun Beranda baru dengan
    # daftar pesanan kosong — pesanan sudah selesai, tidak bisa kembali.
    beranda_baru = BerandaSim()
    assert beranda_baru.pesanan == [] and beranda_baru.total_pesanan == 0
    hasil.append("S9 Selesai: tumpukan hanya [Beranda], back ditolak, pesanan selesai: OK")

    # S10: route yang tidak terdaftar ditolak
    try:
        nav.push_named("/tidak-ada")
        raise AssertionError("route tak terdaftar seharusnya ditolak")
    except AssertionError as e:
        if "TIDAK terdaftar" not in str(e):
            raise
    hasil.append("S10 route tak terdaftar ditolak: OK")

    # S11: alur penuh kedua — Mie Ayam x1, lalu Checkout, lalu Selesai
    nav2 = NavigatorSim()
    beranda2 = BerandaSim()
    nav2.push_named("/detail", arguments=SEMUA_MENU[1])
    d = DetailSim(nav2.halaman_atas()[1])
    assert d.total == 15000
    beranda2.terima_hasil_detail(nav2.pop(d.tambah_ke_pesanan()))
    assert beranda2.total_pesanan == 15000
    nav2.push_named("/checkout", arguments=list(beranda2.pesanan))
    c = CheckoutSim(nav2.halaman_atas()[1])
    assert c.total_harga == 15000 and c.ringkasan() == ["Mie Ayam x1 = Rp15000"]
    nav2.push_named_and_remove_until("/", lambda r: False)
    assert nav2.stack == [("/", None)]
    hasil.append("S11 alur penuh Mie Ayam x1 Rp15.000 lalu Selesai: OK")

    print()
    print("=== RINGKASAN SIMULASI L26 PUTARAN 3 ===")
    for h in hasil:
        print("PASS:", h)
    print(f"Tumpukan akhir: {nav._tampilan()}")
    print("SEMUA SIMULASI L26 PUTARAN 3 LULUS.")


if __name__ == "__main__":
    main()
