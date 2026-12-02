"""L32 Putaran 2 — Sistem Pesanan Makanan: Observer + Factory + Singleton.

Sudut berbeda dari Putaran 1 (Strategy untuk diskon): di sini tiga
pattern digabung dalam satu program.
- Observer : Pesanan (subject) memberitahu semua observer terdaftar
  setiap kali status berubah; observer bisa berhenti berlangganan.
- Factory  : buat_notifikasi() membuat channel notifikasi (Email,
  WhatsApp, SMS, Push) berdasarkan pilihan pelanggan; Pesanan tidak
  perlu tahu detail pembuatan tiap channel.
- Singleton: LoggerPesanan hanya punya satu instance, dari mana pun
  ia dipanggil — semua perubahan status tercatat di satu tempat.
"""

# ------------------------------------------------------------------
# Singleton: LoggerPesanan
# ------------------------------------------------------------------
class LoggerPesanan:
    """Mencatat setiap perubahan status. Hanya satu instance yang
    pernah ada (pola Singleton via __new__)."""

    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._riwayat = []
        return cls._instance

    def catat(self, pesan):
        self._riwayat.append(pesan)
        print(f"[LOG] {pesan}")

    def riwayat(self):
        return list(self._riwayat)


# ------------------------------------------------------------------
# Factory: channel notifikasi
# ------------------------------------------------------------------
class NotifikasiEmail:
    def kirim(self, penerima, pesan):
        print(f"  [Email -> {penerima}] {pesan}")


class NotifikasiWhatsApp:
    def kirim(self, penerima, pesan):
        print(f"  [WhatsApp -> {penerima}] {pesan}")


class NotifikasiSMS:
    def kirim(self, penerima, pesan):
        print(f"  [SMS -> {penerima}] {pesan}")


class NotifikasiPush:
    """Channel baru (tantangan akhir). Ditambahkan tanpa mengubah
    kelas Pesanan sama sekali — cukup daftarkan di factory."""

    def kirim(self, penerima, pesan):
        print(f"  [Push -> {penerima}] {pesan}")


def buat_notifikasi(jenis):
    """Factory: membuat channel berdasarkan nama, tanpa Pesanan
    perlu tahu class konkret di baliknya."""
    channel = {
        "email": NotifikasiEmail,
        "whatsapp": NotifikasiWhatsApp,
        "sms": NotifikasiSMS,
        "push": NotifikasiPush,
    }
    try:
        return channel[jenis.lower()]()
    except KeyError:
        raise ValueError(f"Channel notifikasi tidak dikenal: {jenis}")


# ------------------------------------------------------------------
# Observer: Pelanggan dan Kurir
# ------------------------------------------------------------------
class Pelanggan:
    """Observer yang menerima update lewat channel pilihannya."""

    def __init__(self, nama, jenis_notifikasi):
        self.nama = nama
        self.channel = buat_notifikasi(jenis_notifikasi)

    def update(self, pesanan):
        pesan = (
            f"Halo {self.nama}, pesanan #{pesanan.nomor} kini "
            f"'{pesanan.status}'."
        )
        self.channel.kirim(self.nama, pesan)


class Kurir:
    """Observer yang menerima update sebagai instruksi kerja."""

    def __init__(self, nama):
        self.nama = nama

    def update(self, pesanan):
        print(
            f"  [Kurir {self.nama}] Pesanan #{pesanan.nomor} "
            f"berstatus '{pesanan.status}' — siapkan langkah berikutnya."
        )


# ------------------------------------------------------------------
# Subject: Pesanan
# ------------------------------------------------------------------
class Pesanan:
    STATUS_AWAL = "Dipesan"

    def __init__(self, nomor):
        self.nomor = nomor
        self.status = self.STATUS_AWAL
        self._observer = []
        self._logger = LoggerPesanan()

    def daftarkan(self, observer):
        self._observer.append(observer)

    def hapus(self, observer):
        self._observer.remove(observer)

    def _beritahu_semua(self):
        for observer in list(self._observer):
            observer.update(self)

    def ubah_status(self, status_baru):
        self.status = status_baru
        self._logger.catat(f"Pesanan #{self.nomor} -> '{status_baru}'")
        self._beritahu_semua()


# ------------------------------------------------------------------
# Uji: 2 pelanggan + 1 kurir, 3 perubahan status, hapus 1 pelanggan
# ------------------------------------------------------------------
def main():
    # Bukti Singleton: dua pemanggilan = satu objek yang sama.
    logger_a = LoggerPesanan()
    logger_b = LoggerPesanan()
    print(f"Logger satu instance? {logger_a is logger_b} "
          f"(id sama: {id(logger_a) == id(logger_b)})")

    pesanan = Pesanan(nomor=101)
    andi = Pelanggan("Andi", "email")
    budi = Pelanggan("Budi", "whatsapp")
    kurir = Kurir("Citra")

    pesanan.daftarkan(andi)
    pesanan.daftarkan(budi)
    pesanan.daftarkan(kurir)

    print("\n--- Status 1: Disiapkan (semua observer menerima) ---")
    pesanan.ubah_status("Disiapkan")

    print("\n--- Budi berhenti berlangganan ---")
    pesanan.hapus(budi)

    print("\n--- Status 2: Diantar (Budi TIDAK lagi menerima) ---")
    pesanan.ubah_status("Diantar")

    print("\n--- Status 3: Selesai (Budi TIDAK lagi menerima) ---")
    pesanan.ubah_status("Selesai")

    print("\n--- Riwayat logger (semua perubahan tercatat) ---")
    for baris in logger_a.riwayat():
        print(f"  - {baris}")
    print(f"Total perubahan tercatat: {len(logger_a.riwayat())}")

    print("\n--- Channel baru Push Notification (tanpa ubah Pesanan) ---")
    dewi = Pelanggan("Dewi", "push")
    pesanan.daftarkan(dewi)
    pesanan.ubah_status("Dipesan")  # status contoh untuk demo channel baru

    print("\n--- Kapan TIDAK memakai Observer ---")
    print("Jika hanya ada SATU penerima dan status JARANG berubah, "
          "Observer menambah kerumitan tanpa manfaat: cukup panggil "
          "penerima itu langsung saat status berubah. Observer baru "
          "sepadan saat ada banyak penerima yang bisa bertambah/"
          "berkurang, atau saat pengirim tidak boleh tahu siapa saja "
          "penerimanya.")


if __name__ == "__main__":
    main()
