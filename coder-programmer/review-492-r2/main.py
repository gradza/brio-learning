"""492 r2: handler antrean serverless lokal — idempotency, partial batch,
deadline, duplikat bersamaan. Klien DB tiruan di luar handler (warm reuse),
state pesanan TIDAK di variabel global handler, melainkan store eksternal.
"""
import json, threading, time

class StoreEksternal:
    """Meniru conditional write + TTL di penyimpanan eksternal."""
    def __init__(self):
        self.lock = threading.Lock(); self.data = {}
    def klaim(self, order_id):
        with self.lock:
            if order_id in self.data:
                return False  # sudah PROCESSING/COMPLETED
            self.data[order_id] = {"status": "PROCESSING",
                                   "ttl": time.time() + 3600}
            return True
    def selesai(self, order_id):
        with self.lock:
            self.data[order_id]["status"] = "COMPLETED"

STORE = StoreEksternal()          # di luar handler: dipakai ulang warm
PEMBAYARAN = []                   # catatan eksternal tiruan
cold = [True]

def handler(batch, deadline_s=0.35):
    mulai = time.time(); gagal = []
    for pesan in batch:
        sisa = deadline_s - (time.time() - mulai)
        if sisa <= pesan["simulateDelayMs"] / 1000:
            gagal.append(pesan["messageId"])  # partial: hanya ini retry
            print(json.dumps({"messageId": pesan["messageId"],
                "orderId": pesan["orderId"], "hasil": "lewati-deadline",
                "coldStart": cold[0]}))
            continue
        t0 = time.time()
        if not STORE.klaim(pesan["orderId"]):
            hasil = "duplikat-dilewati"
        else:
            time.sleep(pesan["simulateDelayMs"] / 1000)
            PEMBAYARAN.append((pesan["orderId"], pesan["amount"]))
            STORE.selesai(pesan["orderId"]); hasil = "dibayar"
        print(json.dumps({"messageId": pesan["messageId"],
            "orderId": pesan["orderId"], "hasil": hasil,
            "durasiMs": round((time.time()-t0)*1000),
            "coldStart": cold[0]}))
    cold[0] = False
    return {"batchItemFailures": gagal}

def pesan(mid, oid, delay=10):
    return {"messageId": mid, "orderId": oid, "amount": 100,
            "simulateDelayMs": delay}

# 1 batch normal
r = handler([pesan("m1", "o1"), pesan("m2", "o2")])
assert r["batchItemFailures"] == [] and len(PEMBAYARAN) == 2
# 2 duplikat setelah sukses
r = handler([pesan("m3", "o1")])
assert len(PEMBAYARAN) == 2
# 3 duplikat bersamaan (dua thread, order sama)
hasil_thread = []
def kirim(mid):
    hasil_thread.append(handler([pesan(mid, "o3", 50)]))
ts = [threading.Thread(target=kirim, args=(f"m{i}",)) for i in (4, 5)]
for t in ts: t.start()
for t in ts: t.join()
assert [o for o, _ in PEMBAYARAN].count("o3") == 1, PEMBAYARAN
# 4 campuran: satu sangat lambat + valid lain
r = handler([pesan("m6", "o4", 5000), pesan("m7", "o5", 10)],
            deadline_s=0.2)
assert r["batchItemFailures"] == ["m6"]
assert [o for o, _ in PEMBAYARAN].count("o5") == 1
print("pembayaran tercatat:", PEMBAYARAN)
print("Penilaian: FaaS cocok untuk beban antrean tak menentu dan "
      "skala-ke-nol; layanan selalu berjalan lebih baik bila latensi "
      "konstan/cold start tak tertoleransi atau koneksi persisten wajib.")
print("492 r2 OK")
