# 458 Handler notifikasi (review ronde 3) - SIMULASI tanpa layanan push
# sungguhan (tidak ada FCM/APNs/perangkat di VM ini). Payload, dedup,
# validasi entityId, whitelist deepLink, fallback inbox, dan log keputusan
# dimodelkan lokal persis seperti handler di aplikasi.
import re
from dataclasses import dataclass

# Route yang dikenal per type; deepLink WAJIB persis /<type>/<entityId>.
TYPE_DIKENAL = {"pesanan", "promo"}
POLA_ENTITY = re.compile(r"^[A-Za-z0-9][A-Za-z0-9-]{2,}$")

@dataclass
class Payload:
    messageId: str
    type: str
    entityId: str
    deepLink: str
    title: str = ""

class HandlerNotifikasi:
    def __init__(self):
        self.sudah_diproses = set()  # dedup messageId
        self.banner = []             # foreground: banner menunggu tap
        self.pending_cold_start = None  # terminated: tunggu navigasi siap
        self.inbox = []              # fallback
        self.navigasi = []           # route yang benar-benar dinavigasikan
        self.log = []                # (messageId, keputusan, detail)
    def _catat(self, p, keputusan, detail=""):
        self.log.append((p.messageId, keputusan, detail))
    def _valid(self, p):
        return (p.type in TYPE_DIKENAL
                and bool(POLA_ENTITY.match(p.entityId or ""))
                and p.deepLink == f"/{p.type}/{p.entityId}")
    def terima(self, p: Payload, keadaan: str) -> str:
        """keadaan: foreground | background (diketuk) | terminated (diketuk)."""
        if p.messageId in self.sudah_diproses:
            self._catat(p, "diduplikasi", "messageId sudah diproses")
            return "diduplikasi"
        self.sudah_diproses.add(p.messageId)
        if not self._valid(p):
            self.inbox.append(p)  # fallback inbox, JANGAN navigasi ke deepLink liar
            self._catat(p, "fallback", f"deepLink/entityId tak valid: {p.deepLink}")
            return "fallback-inbox"
        self._catat(p, "diterima", keadaan)
        if keadaan == "foreground":
            self.banner.append(p)  # tampilkan banner, belum navigasi
            return "banner-foreground"
        if keadaan == "terminated":
            self.pending_cold_start = p  # navigasi belum siap saat cold start
            return "menunggu-navigasi-siap"
        self._navigasi(p)  # background diketuk: langsung ke tujuan
        return f"dinavigasikan:{p.deepLink}"
    def _navigasi(self, p):
        self.navigasi.append(p.deepLink)
        self._catat(p, "dinavigasikan", p.deepLink)
    def tap_banner(self) -> str:
        if not self.banner:
            return "tidak-ada-banner"
        p = self.banner.pop(0)  # pop: tap kedua tidak menavigasi lagi
        self._navigasi(p)
        return f"dinavigasikan:{p.deepLink}"
    def navigasi_siap(self) -> str:
        if self.pending_cold_start is None:
            return "tidak-ada-pending"
        p, self.pending_cold_start = self.pending_cold_start, None
        self._navigasi(p)
        return f"dinavigasikan:{p.deepLink}"

m1 = Payload("m1", "pesanan", "ORD-123", "/pesanan/ORD-123", "Pesanan dikirim")
m2 = Payload("m2", "promo", "PROMO-9", "/promo/PROMO-9", "Promo akhir tahun")
m3 = Payload("m3", "pesanan", "ORD-124", "/pesanan/ORD-124", "Pesanan tiba")
m4 = Payload("m4", "promo", "PROMO-9", "/admin/hapus-semua", "Klik di sini")
m5 = Payload("m5", "pesanan", "../admin", "/pesanan/../admin", "Pesanan aneh")

app = HandlerNotifikasi()
kasus = []
# Kasus 1: foreground -> banner dulu, navigasi hanya sesudah tap.
kasus.append(("1 foreground terima", app.terima(m1, "foreground"), "banner-foreground"))
assert app.navigasi == []
kasus.append(("1 foreground tap banner", app.tap_banner(), "dinavigasikan:/pesanan/ORD-123"))
kasus.append(("1 tap banner lagi", app.tap_banner(), "tidak-ada-banner"))
# Kasus 2: ketuk dari background -> langsung navigasi.
kasus.append(("2 ketuk background", app.terima(m2, "background"), "dinavigasikan:/promo/PROMO-9"))
# Kasus 3: ketuk dari terminated -> pending sampai navigasi siap, lalu sekali.
kasus.append(("3 ketuk terminated", app.terima(m3, "terminated"), "menunggu-navigasi-siap"))
assert app.navigasi == ["/pesanan/ORD-123", "/promo/PROMO-9"]  # belum navigasi
kasus.append(("3 navigasi siap", app.navigasi_siap(), "dinavigasikan:/pesanan/ORD-124"))
kasus.append(("3 navigasi siap lagi", app.navigasi_siap(), "tidak-ada-pending"))
# Kasus 4a: duplikat messageId yang sama -> diduplikasi, tanpa navigasi ulang.
kasus.append(("4a duplikat m2", app.terima(m2, "background"), "diduplikasi"))
# Kasus 4b: deepLink tak dikenal + entityId tak valid -> fallback inbox.
kasus.append(("4b deepLink tak dikenal", app.terima(m4, "background"), "fallback-inbox"))
kasus.append(("4b entityId tak valid", app.terima(m5, "background"), "fallback-inbox"))

print(f"{'kasus':28} {'harap':36} {'aktual':36}")
for nama, aktual, harap in kasus:
    print(f"{nama:28} {harap:36} {aktual:36}")
    assert aktual == harap, nama

print("log keputusan:")
for message_id, keputusan, detail in app.log:
    print(f"  {message_id}: {keputusan} ({detail})")
assert {k for _, k, _ in app.log} == {"diterima", "diduplikasi",
                                      "dinavigasikan", "fallback"}
assert [p.messageId for p in app.inbox] == ["m4", "m5"]
assert app.banner == [] and app.pending_cold_start is None

# Bukti tak navigasi ganda: kirim ulang SEMUA payload di keadaan apa pun.
nav_sebelum = list(app.navigasi)
for p in (m1, m2, m3, m4, m5):
    for keadaan in ("foreground", "background", "terminated"):
        assert app.terima(p, keadaan) == "diduplikasi"
assert app.navigasi == nav_sebelum == ["/pesanan/ORD-123", "/promo/PROMO-9",
                                       "/pesanan/ORD-124"]
assert len(app.navigasi) == len(set(app.navigasi)) == 3
print(f"navigasi akhir={app.navigasi} inbox={[p.messageId for p in app.inbox]}")
print("Prinsip: dedup messageId SEBELUM bertindak, validasi type+entityId dan "
      "deepLink harus persis route yang dikenal, sisanya fallback inbox; "
      "foreground cukup banner, terminated menunggu navigasi siap.")
print("OK 458 r3 4 kasus benar, log diterima/diduplikasi/dinavigasikan/fallback, "
      "tanpa navigasi ganda")
