# 444 Serverless idempoten (review ronde 3) - webhook pembayaran simulasi lokal.
# Penjelasan: 'cek dulu, proses kemudian' berlomba saat konkuren (dua-duanya lolos cek);
# klaim atomik insert-if-absent sebelum efek samping + Idempotency-Key diteruskan ke API.
import threading
class MockAPI:
    def __init__(self): self.transaksi = {}; self.lock = threading.Lock()
    def bayar(self, idempotency_key, amount):
        with self.lock:
            if idempotency_key not in self.transaksi:
                self.transaksi[idempotency_key] = {"transactionId": f"TX-{len(self.transaksi)+1}", "amount": amount}
            return self.transaksi[idempotency_key]
class Handler:
    def __init__(self, api): self.api = api; self.event = {}; self.lock = threading.Lock()
    def terima(self, event_id, order_id, amount, crash_setelah_bayar=False):
        with self.lock:  # klaim atomik insert-if-absent
            lama = self.event.get(event_id)
            if lama and lama["amount"] != amount: return 409, "konflik amount"
            if lama and lama["status"] == "COMPLETED": return 200, lama["hasil"]
            if not lama: self.event[event_id] = {"amount": amount, "status": "PROCESSING", "hasil": None}
        hasil = self.api.bayar(event_id, amount)  # key yang sama diteruskan
        if crash_setelah_bayar: return 500, "crash sebelum tandai selesai"
        with self.lock: self.event[event_id].update(status="COMPLETED", hasil=hasil)
        return 200, hasil
api = MockAPI(); h = Handler(api)
respons = []
ts = [threading.Thread(target=lambda: respons.append(h.terima("E1", "O1", 75000))) for _ in range(10)]
[t.start() for t in ts]; [t.join() for t in ts]
ids = {r[1]["transactionId"] for r in respons}
print("uji A 10 konkuren:", len(api.transaksi), "transaksi, id:", ids)
assert len(api.transaksi) == 1 and len(ids) == 1
kode, _ = h.terima("E2", "O2", 10000, crash_setelah_bayar=True); assert kode == 500
kode, hasil = h.terima("E2", "O2", 10000)  # kirim ulang setelah crash
print("uji B crash+kirim ulang:", kode, hasil, "total transaksi:", len(api.transaksi))
assert kode == 200 and len(api.transaksi) == 2  # E2 tetap 1 transaksi
kode, _ = h.terima("E1", "O1", 99999)
print("uji C amount beda:", kode); assert kode == 409 and len(api.transaksi) == 2
print("444 r3 PASS")
