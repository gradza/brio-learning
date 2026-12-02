# L32 — Putaran 3 (reviewId 53): Sistem Status Pesanan toko online
# Tiga pattern sekaligus dalam satu program:
#   1) Observer  — Pesanan memberitahu semua subscriber saat status berubah.
#   2) Factory   — NotifikasiFactory membuat pengirim sesuai channel subscriber.
#   3) Singleton — PencatatPesanan mencatat semua perubahan status, satu instance.

# ---------------------------------------------------------------------------
# 3) SINGLETON — satu pencatat untuk seluruh aplikasi
# ---------------------------------------------------------------------------
# Pola yang sama seperti Putaran 2: __new__ mengembalikan instance yang sama
# setiap kali dipanggil, jadi riwayat perubahan status tidak pernah terpecah
# ke dua pencatat yang berbeda.

class PencatatPesanan:
    """Satu-satunya pencatat perubahan status pesanan (Singleton)."""
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance.riwayat = []
        return cls._instance

    def catat(self, nomor_pesanan, status_baru):
        self.riwayat.append((nomor_pesanan, status_baru))
        print(f"[LOG] Pesanan #{nomor_pesanan} -> '{status_baru}'")

    def tampilkan_riwayat(self):
        print("\n--- Riwayat pencatat (semua perubahan tercatat) ---")
        for nomor_pesanan, status in self.riwayat:
            print(f"  - Pesanan #{nomor_pesanan} -> '{status}'")
        print(f"Total perubahan tercatat: {len(self.riwayat)}")


# ---------------------------------------------------------------------------
# 2) FACTORY — pengirim notifikasi dibuat dari channel, tanpa if-else
#    berantai di kode utama
# ---------------------------------------------------------------------------

class PengirimEmail:
    def kirim(self, penerima, pesan):
        print(f"  [Email -> {penerima}] {pesan}")


class PengirimWhatsApp:
    def kirim(self, penerima, pesan):
        print(f"  [WhatsApp -> {penerima}] {pesan}")


class PengirimPush:
    def kirim(self, penerima, pesan):
        print(f"  [Push -> {penerima}] {pesan}")


class NotifikasiFactory:
    """Membuat pengirim notifikasi berdasarkan channel yang diminta.

    Channel baru cukup didaftarkan di kamus ini — kode Pesanan dan kode
    subscriber tidak perlu disentuh sama sekali.
    """
    _pengirim = {
        "Email": PengirimEmail,
        "WhatsApp": PengirimWhatsApp,
        "Push": PengirimPush,
    }

    @classmethod
    def buat(cls, channel):
        kelas_pengirim = cls._pengirim.get(channel)
        if kelas_pengirim is None:
            raise ValueError(f"Channel '{channel}' belum terdaftar di factory.")
        return kelas_pengirim()

    @classmethod
    def daftarkan(cls, channel, kelas_pengirim):
        """Mendaftarkan channel baru tanpa mengubah kode yang sudah ada."""
        cls._pengirim[channel] = kelas_pengirim


# ---------------------------------------------------------------------------
# 1) OBSERVER — Pesanan (subject) + subscriber yang diberitahu otomatis
# ---------------------------------------------------------------------------

class Pesanan:
    """Subject: menyimpan status dan daftar subscriber.

    Pesanan TIDAK mengenal detail subscriber — ia hanya tahu setiap
    subscriber punya metode terima_pemberitahuan(). Subscriber baru
    (dan channel baru) bisa ditambahkan tanpa mengubah class ini.
    """
    STATUS_VALID = ("Dibuat", "Dibayar", "Dikirim", "Selesai")

    def __init__(self, nomor_pesanan):
        self.nomor_pesanan = nomor_pesanan
        self.status = "Dibuat"
        self._subscriber = []
        self._pencatat = PencatatPesanan()

    def tambah_subscriber(self, subscriber):
        self._subscriber.append(subscriber)

    def hapus_subscriber(self, subscriber):
        self._subscriber.remove(subscriber)

    def ubah_status(self, status_baru):
        if status_baru not in self.STATUS_VALID:
            raise ValueError(f"Status '{status_baru}' tidak dikenal.")
        self.status = status_baru
        self._pencatat.catat(self.nomor_pesanan, status_baru)
        self._beritahu_semua()

    def _beritahu_semua(self):
        for subscriber in self._subscriber:
            subscriber.terima_pemberitahuan(self.nomor_pesanan, self.status)


class Pelanggan:
    """Subscriber: menerima kabar lewat channel pilihannya sendiri."""
    def __init__(self, nama, channel):
        self.nama = nama
        self._pengirim = NotifikasiFactory.buat(channel)

    def terima_pemberitahuan(self, nomor_pesanan, status):
        pesan = (f"Halo {self.nama}, pesanan #{nomor_pesanan} "
                 f"kini '{status}'.")
        self._pengirim.kirim(self.nama, pesan)


class AdminGudang:
    """Subscriber: butuh instruksi kerja, bukan sapaan pelanggan."""
    def __init__(self, nama, channel):
        self.nama = nama
        self._pengirim = NotifikasiFactory.buat(channel)

    def terima_pemberitahuan(self, nomor_pesanan, status):
        pesan = (f"Pesanan #{nomor_pesanan} berstatus '{status}' — "
                 f"siapkan langkah gudang berikutnya.")
        self._pengirim.kirim(self.nama, pesan)


class Kurir:
    """Subscriber: butuh info pengiriman saat status berubah."""
    def __init__(self, nama, channel):
        self.nama = nama
        self._pengirim = NotifikasiFactory.buat(channel)

    def terima_pemberitahuan(self, nomor_pesanan, status):
        pesan = (f"Pesanan #{nomor_pesanan} berstatus '{status}' — "
                 f"cek jadwal antar.")
        self._pengirim.kirim(self.nama, pesan)


# ---------------------------------------------------------------------------
# TANTANGAN AKHIR — channel baru SMS + subscriber baru Tim CS,
# TANPA mengubah class Pesanan.
# ---------------------------------------------------------------------------

class PengirimSMS:
    def kirim(self, penerima, pesan):
        print(f"  [SMS -> {penerima}] {pesan}")


class TimCS:
    """Subscriber baru: tim customer service yang memantau semua pesanan."""
    def __init__(self, nama, channel):
        self.nama = nama
        self._pengirim = NotifikasiFactory.buat(channel)

    def terima_pemberitahuan(self, nomor_pesanan, status):
        pesan = (f"Pesanan #{nomor_pesanan} berstatus '{status}' — "
                 f"pantau bila pelanggan bertanya.")
        self._pengirim.kirim(self.nama, pesan)


# ---------------------------------------------------------------------------
# UJI — 1 pesanan, 3 subscriber channel berbeda, status diubah 3 kali
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    # Singleton terbukti satu instance?
    pencatat_a = PencatatPesanan()
    pencatat_b = PencatatPesanan()
    print(f"Pencatat satu instance? {pencatat_a is pencatat_b}")

    pesanan = Pesanan(nomor_pesanan=202)
    pesanan.tambah_subscriber(Pelanggan("Rani", "Email"))
    pesanan.tambah_subscriber(AdminGudang("Gudang Pusat", "WhatsApp"))
    pesanan.tambah_subscriber(Kurir("Dedi", "Push"))

    for status_baru in ("Dibayar", "Dikirim", "Selesai"):
        print(f"\n--- Status berubah: {status_baru} ---")
        pesanan.ubah_status(status_baru)

    pencatat_a.tampilkan_riwayat()
    assert len(pencatat_a.riwayat) == 3, "Setiap perubahan harus tercatat TEPAT sekali"
    print("Cek: 3 perubahan status, masing-masing tercatat tepat 1 kali. OK.")

    # --- Tantangan akhir: SMS + Tim CS, Pesanan tidak disentuh ---
    print("\n--- Tantangan akhir: channel SMS + subscriber Tim CS ---")
    NotifikasiFactory.daftarkan("SMS", PengirimSMS)
    pesanan.tambah_subscriber(TimCS("Tim CS", "SMS"))
    print("--- Status kembali ke 'Dibuat' (pesanan baru, contoh ulang) ---")
    pesanan.ubah_status("Dibuat")
    pencatat_a.tampilkan_riwayat()
    assert len(pencatat_a.riwayat) == 4, "Perubahan ke-4 juga harus tercatat sekali"
    print("Cek: SMS terkirim ke Tim CS, 3 subscriber lama tetap menerima. OK.")

# ---------------------------------------------------------------------------
# KAPAN TIDAK MEMAKAI OBSERVER DAN FACTORY? (komentar penutup)
# ---------------------------------------------------------------------------
# Sistem seperti ini sebaiknya TIDAK memakai Observer dan Factory bila hanya
# ada 1 subscriber dan 1 channel yang sudah pasti tidak akan berubah —
# misalnya toko kecil yang status pesanannya hanya dibaca pemiliknya sendiri
# lewat satu email. Dalam kasus itu, memanggil pengirim email langsung dari
# ubah_status() jauh lebih sederhana dan mudah dibaca.
#
# Risiko memaksakan pattern: kode jadi berlapis-lapis (subject, subscriber,
# factory, interface pengirim) untuk masalah yang sebenarnya satu baris;
# orang baru harus melacak alur lewat 4-5 class sebelum paham apa yang
# terjadi, dan setiap perubahan kecil berisiko salah sambung antar-lapisan.
# Pattern baru sepadan saat subscriber/channel sudah lebih dari satu atau
# jelas akan bertambah — persis seperti di program ini.
