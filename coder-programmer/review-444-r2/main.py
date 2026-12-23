# 444 Serverless idempoten (review ronde 2).
# Penjelasan: Set global tidak cukup karena invokasi lain bisa di instance berbeda/
# cold start dengan Set kosong; claim harus atomik di store eksternal bersama
# (Lock di sini mensimulasikan unique constraint/claim atomik penyedia).
import threading, time
class Store:  # database eksternal bersama antar-instance
    def __init__(self): self.data = {}; self.lock = threading.Lock(); self.invoice = 0
class Handler:  # instance serverless; cache lokal kosong tiap cold start
    def __init__(self, store): self.store = store; self.cache_lokal = set()
    def buat_invoice(self, event):
        s = self.store
        with s.lock:  # claim atomik sebelum proses async
            lama = s.data.get(event["eventId"])
            if lama:
                if lama["jumlah"] != event["jumlah"]: return 409, "konflik payload"
                if lama["status"] == "COMPLETED": return 200, lama["hasil"]
                return 202, "duplikat sedang diproses"
            s.data[event["eventId"]] = {"status": "PROCESSING", "jumlah": event["jumlah"], "hasil": None}
        time.sleep(0.1)  # jeda proses di luar lock
        with s.lock:
            s.invoice += 1
            hasil = f"INV-{s.invoice}"
            s.data[event["eventId"]].update(status="COMPLETED", hasil=hasil)
        return 201, hasil

store = Store(); h1 = Handler(store)
ev = {"eventId": "E1", "orderId": "O1", "jumlah": 50000}
hasil_bersamaan = []
threads = [threading.Thread(target=lambda: hasil_bersamaan.append(h1.buat_invoice(ev))) for _ in range(2)]
[t.start() for t in threads]; [t.join() for t in threads]
print("(a) bersamaan:", hasil_bersamaan, "invoice:", store.invoice)
assert store.invoice == 1 and sorted(k for k, _ in hasil_bersamaan) in ([201, 202], [200, 201])
h2 = Handler(store)  # cold start: cache lokal kosong, store sama
kode, hasil = h2.buat_invoice(ev)
print("(b) cold start kirim ulang:", kode, hasil)
assert (kode, hasil) == (200, "INV-1") and store.invoice == 1
kode, _ = h2.buat_invoice({"eventId": "E1", "orderId": "O1", "jumlah": 99999})
print("(c) konflik jumlah:", kode); assert kode == 409 and store.invoice == 1
kode, hasil = h2.buat_invoice({"eventId": "E2", "orderId": "O2", "jumlah": 1000})
assert (kode, hasil) == (201, "INV-2")
print("444 r2 PASS: bersamaan+cold start = 1 invoice, konflik 409, event baru jalan")
