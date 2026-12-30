"""Sinkronisasi offline-first sales lapangan (stdlib, sqlite3).

Skema: customers(local_id PK, server_id NULL, name), orders(local_id PK,
customer_local_id FK, qty, status), outbox(operation_id PK, seq, kind,
payload_json, depends_on NULL, status, retries).
Simulasi membuktikan: dependensi pelanggan->pesanan, penggabungan edit qty,
retry idempoten setelah timeout, dan konflik stok tanpa menghapus data lokal.
"""
import json
import sqlite3

SCHEMA = """
CREATE TABLE customers(local_id TEXT PRIMARY KEY, server_id TEXT, name TEXT);
CREATE TABLE orders(local_id TEXT PRIMARY KEY, customer_local_id TEXT, qty INT, status TEXT);
CREATE TABLE outbox(operation_id TEXT PRIMARY KEY, seq INT, kind TEXT,
  payload TEXT, depends_on TEXT, status TEXT, retries INT DEFAULT 0);
"""


class Server:
    """Server pura-pura dengan dedup operation_id dan stok terbatas."""
    def __init__(self, stock=5):
        self.customers, self.orders, self.seen = {}, {}, {}
        self.stock, self.next_id = stock, 1000

    def apply(self, op):
        if op["operation_id"] in self.seen:  # retry: kembalikan hasil pertama
            return self.seen[op["operation_id"]]
        p = json.loads(op["payload"])
        if op["kind"] == "create_customer":
            self.next_id += 1
            result = {"ok": True, "server_id": f"srv-cust-{self.next_id}"}
            self.customers[result["server_id"]] = p["name"]
        elif op["kind"] == "create_order":
            if p["qty"] > self.stock:
                return {"ok": False, "conflict": "stok berubah", "stock": self.stock}
            self.next_id += 1
            result = {"ok": True, "server_id": f"srv-ord-{self.next_id}"}
            self.orders[result["server_id"]] = p
            self.stock -= p["qty"]
        else:
            raise ValueError(op["kind"])
        self.seen[op["operation_id"]] = result
        return result


def backoff_seconds(retries: int) -> int:
    return min(300, 2 ** retries)  # 1,2,4,... maks 5 menit + jitter di produksi


def main() -> None:
    db = sqlite3.connect(":memory:")
    db.executescript(SCHEMA)
    # Offline: buat pelanggan lalu pesanan; qty diubah dua kali sebelum sync.
    db.execute("INSERT INTO customers VALUES ('loc-c1', NULL, 'Toko Berkah')")
    db.execute("INSERT INTO orders VALUES ('loc-o1', 'loc-c1', 2, 'pending')")
    db.execute("INSERT INTO outbox VALUES ('op-c1',1,'create_customer',? ,NULL,'pending',0)",
               (json.dumps({"name": "Toko Berkah"}),))
    db.execute("INSERT INTO outbox VALUES ('op-o1',2,'create_order',?,'op-c1','pending',0)",
               (json.dumps({"customer": "loc-c1", "qty": 2}),))
    # Edit qty 2 -> 3 -> 4 sebelum sync: GABUNG ke payload op yang sama.
    # Alasan: pesanan belum pernah sampai server, jadi satu create dengan nilai
    # akhir cukup; operation_id dipertahankan agar tetap idempoten. (Bila sudah
    # pernah terkirim, edit harus jadi operasi update berurutan, bukan gabung.)
    for qty in (3, 4):
        db.execute("UPDATE orders SET qty=? WHERE local_id='loc-o1'", (qty,))
        db.execute("UPDATE outbox SET payload=? WHERE operation_id='op-o1'",
                   (json.dumps({"customer": "loc-c1", "qty": qty}),))

    server = Server(stock=5)
    ops = [dict(zip(("operation_id", "seq", "kind", "payload", "depends_on", "status", "retries"), r))
           for r in db.execute("SELECT * FROM outbox ORDER BY seq")]
    assert [o["operation_id"] for o in ops] == ["op-c1", "op-o1"]
    # (1) Pesanan tidak boleh jalan sebelum dependensinya sukses.
    assert ops[1]["depends_on"] == "op-c1"
    r_cust = server.apply(ops[0])
    db.execute("UPDATE customers SET server_id=? WHERE local_id='loc-c1'", (r_cust["server_id"],))
    # ID lokal diganti ID server di payload pesanan sebelum dikirim.
    payload = json.loads(ops[1]["payload"]); payload["customer"] = r_cust["server_id"]
    ops[1]["payload"] = json.dumps(payload)

    # (3) Server menyimpan pesanan tetapi respons hilang (timeout) -> retry
    # dengan operation_id SAMA tidak membuat pesanan ganda.
    first = server.apply(ops[1])          # respons "hilang"
    retry = server.apply(ops[1])          # retry aplikasi
    assert first == retry and len(server.orders) == 1, "retry tidak boleh menggandakan pesanan"
    assert list(server.orders.values())[0]["qty"] == 4, "qty gabungan akhir yang terkirim"
    # Operasi boleh dihapus dari outbox hanya setelah ack server diterima.
    db.execute("DELETE FROM outbox WHERE operation_id IN ('op-c1','op-o1')")

    # (4) Konflik stok: data lokal dipertahankan, ditandai conflict, pilihan
    # resolusi untuk pengguna (lihat catatan.md), bukan dihapus diam-diam.
    db.execute("INSERT INTO orders VALUES ('loc-o2','loc-c1',99,'pending')")
    db.execute("INSERT INTO outbox VALUES ('op-o2',3,'create_order',?,'op-c1','pending',0)",
               (json.dumps({"customer": r_cust["server_id"], "qty": 99}),))
    op2 = dict(zip(("operation_id", "seq", "kind", "payload", "depends_on", "status", "retries"),
                   db.execute("SELECT * FROM outbox WHERE operation_id='op-o2'").fetchone()))
    res = server.apply(op2)
    assert not res["ok"] and res["conflict"] == "stok berubah"
    db.execute("UPDATE orders SET status='conflict' WHERE local_id='loc-o2'")
    db.execute("UPDATE outbox SET status='conflict', retries=retries+1 WHERE operation_id='op-o2'")
    assert db.execute("SELECT qty,status FROM orders WHERE local_id='loc-o2'").fetchone() == (99, "conflict")
    assert [backoff_seconds(i) for i in range(5)] == [1, 2, 4, 8, 16]
    print("OK 506-r2: dependensi, gabung edit pra-sync, retry idempoten, konflik stok — assert lulus")


if __name__ == "__main__":
    main()
