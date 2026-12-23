"""474 r2: worker outbox kasir lapangan - timeout ambigu, 409, 503.
Urutan per pesanan dijaga, idempotency key tetap, backoff utk 503,
409 tidak di-retry membabi buta melainkan minta pilihan pengguna."""
class Server:
    def __init__(self):
        self.diproses = {}       # idempotency_key -> hasil
        self.pesanan = 0; self.pembayaran = 0; self.stok = 0  # stok habis di server
    def kirim(self, aksi, percobaan):
        k = aksi["key"]
        if k in self.diproses:
            return 200, "duplikat-dikenali:" + self.diproses[k]
        if aksi["jenis"] == "buat_pesanan":
            self.pesanan += 1; self.diproses[k] = "pesanan-42"
            if percobaan == 1:
                return None, "timeout: respons hilang padahal server memproses"
            return 200, "pesanan-42"
        if aksi["jenis"] == "tambah_item":
            if self.stok == 0:
                return 409, "konflik: stok berubah di server"
            self.diproses[k] = "item-ditambah"; return 200, "item-ditambah"
        if aksi["jenis"] == "bayar":
            if percobaan == 1:
                return 503, "server sibuk sementara"
            self.pembayaran += 1; self.diproses[k] = "bayar-ok"
            return 200, "bayar-ok"
        raise ValueError(aksi)

def backoff(percobaan):  # detik: 1,2,4,8 (dihitung, tidak benar-benar tidur)
    return min(2 ** (percobaan - 1), 30)

def sinkron(outbox, server):
    timeline = []
    for aksi in outbox:  # berurutan per pesanan: A lalu B lalu C
        percobaan = 0
        while True:
            percobaan += 1
            status, pesan = server.kirim(aksi, percobaan)
            timeline.append((aksi["id"], percobaan, status, pesan))
            if status == 200:
                aksi["status"] = "selesai"; break
            if status == 409:  # konflik: berhenti, pengguna memilih, BUKAN retry
                aksi["status"] = "konflik-perlu-pilihan-pengguna"; break
            # None (timeout ambigu) / 503: retry kunci SAMA setelah backoff
            timeline.append((aksi["id"], percobaan, "tunggu", f"backoff {backoff(percobaan)}d, key tetap {aksi['key']}"))
            assert percobaan < 5
    return timeline

server = Server()
outbox = [
    {"id": "A", "jenis": "buat_pesanan", "key": "ord42-A", "status": "pending"},
    {"id": "B", "jenis": "tambah_item", "key": "ord42-B", "status": "pending"},
    {"id": "C", "jenis": "bayar", "key": "ord42-C", "status": "pending"},
]
for baris in sinkron(outbox, server):
    print(baris)
status = {a["id"]: a["status"] for a in outbox}
assert status == {"A": "selesai", "B": "konflik-perlu-pilihan-pengguna", "C": "selesai"}
assert server.pesanan == 1 and server.pembayaran == 1  # tidak ada ganda
# Kasus uji: (1) timeout A -> 1 pesanan; (2) 409 B -> tidak retry, pilihan pengguna;
# (3) 503 C -> backoff lalu sukses, 1 pembayaran. Ketiganya terbukti di atas.
assert [backoff(i) for i in (1, 2, 3, 4)] == [1, 2, 4, 8]
print("A selesai via duplikat-dikenali, B konflik menunggu pengguna, C sukses setelah 503")
print("474 r2 OK")
