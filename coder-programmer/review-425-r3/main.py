# Review 425 r3 - Album Pengguna: Future disimpan di state, bukan dibuat di build().
# Flutter tidak tersedia: logika disimulasikan, main.dart artefak pendamping.
class Album:
    def __init__(self, id_, user_id, title):
        self.id, self.user_id, self.title = id_, user_id, title
    @classmethod
    def from_json(cls, j): return cls(j["id"], j["userId"], j["title"])

DATA = {1: [{"id": 1, "userId": 1, "title": "quidem molestiae"},
            {"id": 2, "userId": 1, "title": "sunt qui excepturi"}],
        2: [{"id": 11, "userId": 2, "title": "nihil ut consectetur"}],
        999: []}  # sukses tapi kosong

class LayarAlbum:
    def __init__(self, fetcher):
        self.fetcher, self.user_id = fetcher, 1
        self.future = None       # Future<List<Album>> di variabel state
        self.jumlah_fetch = 0
        self._mulai()            # initState
    def _mulai(self):
        self.jumlah_fetch += 1
        try:
            status, body = self.fetcher(self.user_id)
            if status != 200: raise RuntimeError(f"HTTP {status}")
            self.state = "kosong" if not body else "sukses"
            self.albums = [Album.from_json(j) for j in body]
            self.pesan = "Tidak ada album untuk pengguna ini" if not body else ""
        except Exception as e:
            self.state, self.albums, self.pesan = "error", [], str(e)
    def pilih(self, user_id):    # event handler dropdown: satu-satunya pemicu fetch
        self.user_id = user_id; self._mulai()
    def coba_lagi(self): self._mulai()
    def build(self):             # render ulang TIDAK membuat Future/fetch baru
        if self.state == "sukses":
            return f"{len(self.albums)} album: " + ", ".join(a.title for a in self.albums)
        return self.pesan

layar = LayarAlbum(lambda uid: (200, DATA[uid]))
assert layar.state == "sukses" and len(layar.albums) == 2
n = layar.jumlah_fetch
for _ in range(5): layar.build()
assert layar.jumlah_fetch == n            # build() berulang tanpa fetch ulang
layar.pilih(2); assert [a.id for a in layar.albums] == [11]
layar.pilih(999)
assert layar.state == "kosong" and "Tidak ada album" in layar.build()  # bukan error
layar.pilih(1); assert len(layar.albums) == 2  # hasil sesuai pilihan terakhir
gagal = LayarAlbum(lambda uid: (500, None))
assert gagal.state == "error" and "500" in gagal.pesan
gagal.fetcher = lambda uid: (200, DATA[uid]); gagal.coba_lagi()
assert gagal.state == "sukses"
print("425 r3 OK: transisi 1-2-999-1, kosong!=error, build tanpa fetch, retry")
