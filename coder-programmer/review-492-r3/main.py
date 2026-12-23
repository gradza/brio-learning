"""492 r3: batch 10 flash sale, timeout+retry, idempotency, parsial.
Klien dummy + konfigurasi di luar handler (cold vs warm terlog).
"""
import time

KLIEN = {"dibuat": time.time()}   # inisialisasi di luar handler
STORE = {}                        # idempotency eksternal tiruan
EFEK = []
_invocasi = [0]

class Konteks:
    def __init__(self, sisa_ms):
        self.batas = time.time() + sisa_ms / 1000
    def getRemainingTimeInMillis(self):
        return max(0, int((self.batas - time.time()) * 1000))

def processOrders(event, context, ambang_ms=30):
    _invocasi[0] += 1
    dingin = _invocasi[0] == 1
    print(f"invocasi #{_invocasi[0]} cold_start={dingin} "
          f"(klien dipakai ulang: {not dingin})")
    belum, gagal = [], []
    for item in event:
        if context.getRemainingTimeInMillis() < ambang_ms:
            belum.append(item["orderId"]); continue
        oid = item["orderId"]
        if STORE.get(oid) == "DONE":
            continue  # lewati tanpa efek samping kedua
        if item.get("rusak"):
            gagal.append(oid); continue  # parsial, batch tidak runtuh
        STORE[oid] = "PROCESSING"
        time.sleep(item.get("delayMs", 2) / 1000)
        EFEK.append(oid); STORE[oid] = "DONE"
    return {"belumDiproses": belum, "gagalParsial": gagal}

batch = [{"orderId": f"o{i}", "delayMs": 2} for i in range(10)]
r = processOrders(batch, Konteks(5000))
assert r == {"belumDiproses": [], "gagalParsial": []} and len(EFEK) == 10
# Skenario 1: batch sama dikirim ulang seluruhnya
r = processOrders(batch, Konteks(5000))
assert len(EFEK) == 10, "efek samping kedua terjadi!"
print("1 kirim ulang: efek tetap 10, semua DONE dilewati")
# Skenario 2: waktu habis di tengah, lalu dilanjutkan
batch2 = [{"orderId": f"p{i}", "delayMs": 40} for i in range(5)]
r = processOrders(batch2, Konteks(90))
print("2 waktu habis:", r)
assert r["belumDiproses"], "harusnya ada yang belum diproses"
sisa = [b for b in batch2 if b["orderId"] in r["belumDiproses"]]
r2 = processOrders(sisa, Konteks(5000))
assert r2["belumDiproses"] == []
assert sorted(EFEK[-5:]) == [f"p{i}" for i in range(5)]
print("2 lanjutan selesai, tiap pesanan tepat sekali")
# Skenario 3: satu rusak di antara valid
batch3 = [{"orderId": "q1"}, {"orderId": "q2", "rusak": True},
          {"orderId": "q3"}]
r = processOrders(batch3, Konteks(5000))
assert r["gagalParsial"] == ["q2"] and "q1" in EFEK and "q3" in EFEK
print("3 parsial:", r)
print("Kesimpulan: FaaS tak cocok bila pekerjaan selalu melebihi "
      "timeout, beban tinggi stabil (biaya per invocasi), atau butuh "
      "koneksi persisten; pilih layanan kontainer selalu berjalan "
      "dengan antrean + worker yang bisa diskalakan manual.")
print("492 r3 OK")
