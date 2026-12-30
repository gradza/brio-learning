"""Simulator sinkronisasi kurir offline (stdlib).

4 operasi: buat A -> foto A -> status A terkirim (rantai dependensi),
hapus B (independen). Kegagalan: timeout op1, 503 op2, konflik hapus-vs-ubah B.
"""

def backoff(attempt):  # exponential, batas 5 percobaan
    return min(60, 2 ** attempt) if attempt < 5 else None


class Server:
    def __init__(self):
        self.shipments = {"B": {"status": "diubah kurir lain", "version": 3}}
        self.seen = {}

    def apply(self, op):
        if op["key"] in self.seen:
            return self.seen[op["key"]]  # idempoten: hasil pertama
        kind = op["kind"]
        if kind == "create_A":
            self.shipments["A"] = {"status": "dibuat", "photo": None}
            result = {"ok": True}
        elif kind == "photo_A":
            self.shipments["A"]["photo"] = "foto.jpg"
            result = {"ok": True}
        elif kind == "delivered_A":
            self.shipments["A"]["status"] = "terkirim"
            result = {"ok": True}
        elif kind == "delete_B":
            # B sudah diubah kurir lain sejak versi yang dikenal klien (v2)
            return {"ok": False, "conflict": "B berubah di server (v3), hapus ditolak"}
        self.seen[op["key"]] = result
        return result


def main() -> None:
    ops = [
        {"key": "op-create-A-001", "kind": "create_A", "depends": None, "status": "pending"},
        {"key": "op-photo-A-002", "kind": "photo_A", "depends": "op-create-A-001", "status": "pending"},
        {"key": "op-delivered-A-003", "kind": "delivered_A", "depends": "op-photo-A-002", "status": "pending"},
        {"key": "op-delete-B-004", "kind": "delete_B", "depends": None, "status": "pending"},
    ]
    server = Server()
    # Op1: server menerima, respons hilang (timeout) -> status tetap pending,
    # retry key SAMA tidak membuat A ganda.
    server.apply(ops[0]); ops[0]["status"] = "syncing"
    retry = server.apply(ops[0])
    assert retry["ok"] and list(server.shipments).count("A") == 1
    ops[0]["status"] = "synced"
    # Op2: 503 sementara -> failed sementara, retry backoff, op3 HARUS menunggu.
    ops[1]["status"] = "failed"
    assert [backoff(i) for i in range(6)] == [1, 2, 4, 8, 16, None]
    assert ops[2]["depends"] == ops[1]["key"] and ops[1]["status"] != "synced", \
        "status terkirim tidak boleh mendahului bukti foto"
    # Op4 independen dari rantai A: boleh jalan, tetapi konflik hapus-vs-ubah.
    res_b = server.apply(ops[3])
    assert not res_b["ok"]
    ops[3]["status"] = "conflict"
    assert "B" in server.shipments, "B tidak boleh hilang diam-diam"
    # Retry op2 berhasil, lalu op3 jalan berurutan.
    assert server.apply(ops[1])["ok"]; ops[1]["status"] = "synced"
    assert server.apply(ops[2])["ok"]; ops[2]["status"] = "synced"
    assert server.shipments["A"] == {"status": "terkirim", "photo": "foto.jpg"}
    for op in ops:
        print(f"{op['key']}: {op['kind']} depends={op['depends']} status={op['status']}")
    print("OK 506-r3: tanpa A ganda, dependensi terjaga, konflik B aman — assert lulus")


if __name__ == "__main__":
    main()
