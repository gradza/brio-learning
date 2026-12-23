# 458 Notifikasi push (review ronde 2) - SIMULASI tanpa server push sungguhan.
# Payload, whitelist route, dedup id, kedaluwarsa, fallback inbox, dan
# perbedaan foreground (banner) vs background (navigasi) dimodelkan lokal.
from dataclasses import dataclass

SEKARANG = 1_700_000_000  # epoch simulasi
ROUTE_DIIZINKAN = {"/promo", "/pesanan", "/inbox", "/profil"}

@dataclass
class Payload:
    id: str
    type: str
    title: str
    deep_link: str
    expires_at: int

class PenerimaPush:
    def __init__(self):
        self.sudah_diproses = set()
        self.inbox = []
        self.navigasi = []   # route yang benar-benar dinavigasikan
        self.banner = []     # banner foreground yang ditampilkan
    def terima(self, p: Payload, keadaan: str) -> str:
        if p.id in self.sudah_diproses:
            return "duplikat-diabaikan"
        self.sudah_diproses.add(p.id)
        if p.expires_at <= SEKARANG:
            return "kedaluwarsa-diabaikan"
        route = p.deep_link if p.deep_link in ROUTE_DIIZINKAN else "/inbox"
        if route == "/inbox" and p.deep_link not in ROUTE_DIIZINKAN:
            self.inbox.append(p)  # fallback: simpan di inbox, jangan navigasi liar
            hasil = "fallback-inbox"
        elif keadaan == "foreground":
            self.banner.append((p.title, route))  # tampilkan banner, BELUM navigasi
            hasil = "banner-foreground"
        else:  # background / terminated: tap membuka deep link
            self.navigasi.append(route)
            hasil = f"navigasi:{route}"
        return hasil
    def tap_banner(self, indeks=0) -> str:
        if indeks >= len(self.banner):
            return "tidak-ada-banner"
        _, route = self.banner.pop(indeks)  # pop: tap kedua tidak menavigasi lagi
        self.navigasi.append(route)
        return f"navigasi:{route}"

valid = Payload("n1", "promo", "Promo akhir tahun", "/promo", SEKARANG + 3600)
duplikat = Payload("n1", "promo", "Promo akhir tahun", "/promo", SEKARANG + 3600)
kedaluwarsa = Payload("n2", "promo", "Promo kemarin", "/promo", SEKARANG - 1)
asing = Payload("n3", "promo", "Klik di sini", "/admin/hapus-semua", SEKARANG + 3600)
valid_bg = Payload("n4", "pesanan", "Pesanan dikirim", "/pesanan", SEKARANG + 3600)

app = PenerimaPush()
kasus = [
    ("valid foreground", app.terima(valid, "foreground"), "banner-foreground"),
    ("duplikat id sama", app.terima(duplikat, "foreground"), "duplikat-diabaikan"),
    ("kedaluwarsa", app.terima(kedaluwarsa, "background"), "kedaluwarsa-diabaikan"),
    ("deepLink tak dikenal", app.terima(asing, "background"), "fallback-inbox"),
    ("valid background", app.terima(valid_bg, "background"), "navigasi:/pesanan"),
    ("tap banner", app.tap_banner(), "navigasi:/promo"),
    ("tap banner lagi", app.tap_banner(), "tidak-ada-banner"),
]
print(f"{'kasus':24} {'harap':24} {'aktual':24}")
for nama, aktual, harap in kasus:
    print(f"{nama:24} {harap:24} {aktual:24}")
    assert aktual == harap, nama

# Tidak ada navigasi ganda: tiap payload valid menavigasi tepat sekali.
assert app.navigasi == ["/pesanan", "/promo"], app.navigasi
assert len(app.inbox) == 1 and app.inbox[0].id == "n3"
assert app.banner == []
# Kirim ulang semua payload: semuanya duplikat, navigasi tidak bertambah.
for p in (valid, kedaluwarsa, asing, valid_bg):
    assert app.terima(p, "background") == "duplikat-diabaikan"
assert app.navigasi == ["/pesanan", "/promo"]
print(f"navigasi akhir={app.navigasi} inbox={[p.id for p in app.inbox]} banner={app.banner}")
print("Prinsip: whitelist route (jangan percaya deepLink mentah), dedup by id, "
      "cek expiresAt sebelum bertindak, foreground cukup banner sampai user tap.")
print("OK 458 r2 4 kasus + foreground/background benar, tanpa navigasi ganda")
