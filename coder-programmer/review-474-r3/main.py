"""474 r3: outbox inspeksi lapangan - coalescing, tombstone, baseVersion,
ack-only delete, backoff, 409 tanpa menimpa, 3 skenario kegagalan."""
import json, pathlib
HERE = pathlib.Path(__file__).parent
# Isi outbox mentah sebelum koneksi kembali
mentah = [
    {"operation": "create", "entityId": "L1", "payload": {"judul": "A"}, "baseVersion": 0,
     "idempotencyKey": "L1-create", "attempts": 0, "nextRetryAt": None},
    {"operation": "update", "entityId": "L1", "payload": {"judul": "A2"}, "baseVersion": 0,
     "idempotencyKey": "L1-upd1", "attempts": 0, "nextRetryAt": None},
    {"operation": "update", "entityId": "L1", "payload": {"judul": "A3", "foto": 2}, "baseVersion": 0,
     "idempotencyKey": "L1-upd2", "attempts": 0, "nextRetryAt": None},
    {"operation": "delete", "entityId": "L2", "payload": {"tombstone": True}, "baseVersion": 5,
     "idempotencyKey": "L2-del", "attempts": 0, "nextRetryAt": None},
    {"operation": "update", "entityId": "L3", "payload": {"status": "selesai"}, "baseVersion": 3,
     "idempotencyKey": "L3-upd", "attempts": 0, "nextRetryAt": None},
]
# Coalescing: create+2 update entitas baru yang belum tersinkron -> 1 create payload akhir.
# Delete entitas yang pernah tersinkron TIDAK digabung/dibuang: tombstone wajib terkirim.
outbox = [dict(mentah[0], payload=mentah[2]["payload"]), mentah[3], mentah[4]]
assert len(outbox) == 3 and outbox[0]["payload"]["judul"] == "A3"
assert outbox[1]["payload"]["tombstone"] is True
for o in outbox:
    print(o["operation"], o["entityId"], "base", o["baseVersion"], o["idempotencyKey"])
class Server:
    def __init__(self):
        self.data = {"L2": {"versi": 5}, "L3": {"versi": 4, "status": "ditinjau-supervisor"}}
        self.kunci = {}
    def kirim(self, op, skenario=None):
        if op["idempotencyKey"] in self.kunci:
            return 200, "duplikat-dikenali"
        if skenario == "timeout-setelah-simpan":
            self._terapkan(op); return None, "timeout"
        if skenario == "error-500":
            return 500, "server error"
        return self._terapkan(op)
    def _terapkan(self, op):
        ent = self.data.get(op["entityId"])
        if ent and op["baseVersion"] != ent["versi"]:
            return 409, f"konflik versi server {ent['versi']} != base {op['baseVersion']}"
        self.kunci[op["idempotencyKey"]] = True
        if op["operation"] == "delete":
            self.data.pop(op["entityId"], None)
        else:
            self.data[op["entityId"]] = {"versi": op["baseVersion"] + 1, **op["payload"]}
        return 200, "ack"
def backoff(attempts):
    return min(2 ** attempts, 60)
# Skenario 1: timeout setelah server menyimpan L1 -> retry kunci sama, tidak ganda
srv = Server(); antre = [dict(o) for o in outbox]
status, _ = srv.kirim(antre[0], "timeout-setelah-simpan")
assert status is None and "L1" in srv.data        # server sudah menyimpan
antre[0]["attempts"] += 1; antre[0]["nextRetryAt"] = f"+{backoff(1)}d"
status, pesan = srv.kirim(antre[0])               # retry idempotencyKey sama
assert status == 200 and pesan == "duplikat-dikenali"
antre.pop(0)                                       # hapus HANYA setelah ack
# Skenario 2: aplikasi ditutup di tengah sinkronisasi -> outbox persisten di berkas
(HERE / "outbox.json").write_text(json.dumps(antre))
antre_pulih = json.loads((HERE / "outbox.json").read_text())
assert [o["entityId"] for o in antre_pulih] == ["L2", "L3"]  # yang belum ack tetap ada
# Skenario 3: error 500 pada delete L2 -> tetap di outbox, backoff, lalu sukses
status, _ = srv.kirim(antre_pulih[0], "error-500")
assert status == 500 and "L2" in srv.data
status, _ = srv.kirim(antre_pulih[0])
assert status == 200 and "L2" not in srv.data     # tombstone terkirim, terhapus
# Konflik L3: supervisor mengubah duluan (versi 4 vs base 3) -> 409, data server utuh
status, pesan = srv.kirim(antre_pulih[1])
assert status == 409 and srv.data["L3"]["status"] == "ditinjau-supervisor"
print("409 L3:", pesan, "| data server tidak ditimpa; pengguna memilih penyelesaian")
print("timeout/restart/500: tidak ada data ganda atau hilang; ack-only delete terbukti")
print("474 r3 OK")
