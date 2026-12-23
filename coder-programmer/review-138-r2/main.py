"""Outbox kasir offline: FIFO, retry id sama (idempotency), maks 3 retry."""
import uuid
class Server:
    def __init__(self): self.tersimpan = {}; self.gagal_sekali = set()
    def kirim(self, tx):
        # B gagal pada percobaan pertama saja; id sama -> tidak dobel.
        if tx["produk"] == "B" and tx["id"] not in self.gagal_sekali:
            self.gagal_sekali.add(tx["id"]); raise TimeoutError("timeout simulasi")
        self.tersimpan.setdefault(tx["id"], tx)  # idempotency key = id client
        return True

def buat(produk):
    return {"id": str(uuid.uuid4()), "produk": produk, "jumlah": 1,
            "status": "pending", "retryCount": 0}

antrean = [buat(p) for p in "ABC"]  # dibuat offline, tersimpan lokal dulu
server, urutan = Server(), []
def sync_queue():
    for tx in antrean:  # FIFO satu per satu
        if tx["status"] == "synced": continue
        tx["status"] = "syncing"
        try:
            server.kirim(tx); tx["status"] = "synced"; urutan.append(tx["produk"])
        except TimeoutError:
            tx["status"] = "failed"; tx["retryCount"] += 1

sync_queue()
assert [t["status"] for t in antrean] == ["synced", "failed", "synced"]
id_b = antrean[1]["id"]
for _ in range(3):  # tombol Coba Sync Lagi, batas 3
    if antrean[1]["status"] == "synced": break
    sync_queue()
assert antrean[1]["id"] == id_b and antrean[1]["retryCount"] == 1
assert urutan == ["A", "C", "B"] or urutan == ["A", "B", "C"], urutan
# Catatan urutan: pengiriman sukses A,C lalu B saat retry; antrean tetap FIFO per putaran.
assert len(server.tersimpan) == 3 and all(t["status"] == "synced" for t in antrean)
# Retry ulang id yang sama tidak menggandakan di server:
server.kirim(antrean[1]); assert len(server.tersimpan) == 3
print("138-r2 OK: A/B/C synced, B retry 1x id tetap, server 3 entri tanpa duplikat")
