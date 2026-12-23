# Review 425 r2 - Cari Detail Pengguna: state machine jujur (Flutter/Dart tidak
# tersedia di VM; logika Future/state disimulasikan, main.dart artefak pendamping).
class User:
    def __init__(self, nama, email, kota, perusahaan):
        self.nama, self.email, self.kota, self.perusahaan = nama, email, kota, perusahaan
    @classmethod
    def from_json(cls, j):
        return cls(j["name"], j["email"], j["address"]["city"], j["company"]["name"])

class HttpError(Exception):
    def __init__(self, status): self.status = status

DATA = {1: {"name": "Leanne Graham", "email": "[EMAIL-REDACTED]",
            "address": {"city": "Gwenborough"}, "company": {"name": "Romaguera"}}}

class LayarCari:
    def __init__(self, fetcher):
        self.fetcher = fetcher
        self.state = "awal"          # awal|loading|sukses|tidak_ditemukan|error|validasi
        self.user = None
        self.pesan = "Masukkan ID pengguna untuk mulai."
        self.tombol_aktif = True
        self.id_terakhir = None
        self.jumlah_request = 0
    def cari(self, teks):
        teks = (teks or "").strip()
        if not teks.isdigit():
            self.state, self.pesan = "validasi", "ID harus angka dan tidak boleh kosong."
            return  # tanpa request
        self.id_terakhir = int(teks)
        self._muat()
    def coba_lagi(self):
        assert self.id_terakhir is not None
        self._muat()
    def _muat(self):
        self.state, self.tombol_aktif = "loading", False
        self.jumlah_request += 1
        try:
            j = self.fetcher(self.id_terakhir, self)
            self.user, self.state = User.from_json(j), "sukses"
        except HttpError as e:
            if e.status == 404:
                self.state, self.pesan = "tidak_ditemukan", "Pengguna tidak ditemukan"
            else:
                self.state, self.pesan = "error", f"Error server {e.status}. Coba Lagi?"
        except ConnectionError:
            self.state, self.pesan = "error", "Tidak ada koneksi. Coba Lagi?"
        finally:
            self.tombol_aktif = True

def fetcher_ok(uid, layar):
    assert layar.state == "loading" and not layar.tombol_aktif  # tombol nonaktif saat loading
    if uid not in DATA: raise HttpError(404)
    return DATA[uid]

layar = LayarCari(fetcher_ok)
assert layar.state == "awal"  # petunjuk awal, bukan loading
layar.cari(""); assert layar.state == "validasi" and layar.jumlah_request == 0
layar.cari("abc"); assert layar.state == "validasi" and layar.jumlah_request == 0
layar.cari("1")
assert layar.state == "sukses" and layar.user.kota == "Gwenborough"
assert layar.user.perusahaan == "Romaguera" and layar.tombol_aktif
layar.cari("999")
assert layar.state == "tidak_ditemukan" and layar.pesan == "Pengguna tidak ditemukan"
layar2 = LayarCari(lambda uid, l: (_ for _ in ()).throw(ConnectionError()))
layar2.cari("1"); assert layar2.state == "error" and "koneksi" in layar2.pesan
layar2.fetcher = fetcher_ok; layar2.coba_lagi()  # retry ID terakhir
assert layar2.state == "sukses" and layar2.id_terakhir == 1
print("425 r2 OK: awal/validasi-tanpa-request/loading/sukses/404/error-jaringan/retry")
