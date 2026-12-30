"""Review 522 r3: Daftar Belanja Bersama — konflik edit vs hapus dua perangkat."""
import copy, uuid

def main():
    item = {"id": str(uuid.UUID(int=522)), "nama": "Susu", "jumlah": 2, "version": 1,
            "updatedAt": "2026-12-27T16:30+07:00", "status": "synced", "deletedAt": None}
    server = copy.deepcopy(item)
    a, b = copy.deepcopy(item), copy.deepcopy(item)
    a.update(jumlah=5, version=2, status="pending")                    # A offline: 2 -> 5
    b.update(deletedAt="2026-12-27T16:35+07:00", status="pending")     # B offline: hapus
    outbox = [{"idempotencyKey": "op-a-1", "tipe": "update", "payload": {"jumlah": 5}},
              {"idempotencyKey": "op-b-1", "tipe": "delete", "payload": {}}]
    # A sinkron dulu: server version 2, jumlah 5. Retry A (timeout) tidak menggandakan.
    applied = set()
    for percobaan in (1, 2):
        if "op-a-1" not in applied:
            applied.add("op-a-1"); server.update(jumlah=5, version=2, status="synced")
            print(f"A sinkron percobaan {percobaan}: server jumlah=5 version=2")
        else:
            print(f"A retry percobaan {percobaan}: idempotencyKey sama -> diabaikan, tidak ada duplikat")
    # B sinkron: version B (1) usang terhadap server (2) -> konflik, bukan timpa diam-diam.
    konflik = b["version"] < server["version"]
    print("layar resolusi konflik:")
    print(f"  lokal B : dihapus pada {b['deletedAt']} (berdasar version {b['version']})")
    print(f"  server  : jumlah {server['jumlah']} version {server['version']} (edit A)")
    print("  pilihan : [Pertahankan di Server] [Terapkan Hapus] [Gabungkan Jumlah]")
    assert konflik
    pilihan = "Pertahankan di Server"  # pengguna memutuskan edit A menang
    keputusan = {"pilihan": pilihan, "alasan": "jumlah 5 adalah kebutuhan terbaru yang eksplisit"}
    b = copy.deepcopy(server)          # lokal B diperbarui, item tidak hidup-hilang bergantian
    outbox = [o for o in outbox if o["idempotencyKey"] not in ("op-a-1", "op-b-1")]
    print("keputusan tercatat:", keputusan, "| outbox tersisa:", outbox, "| B sekarang:", b)
    assert server["jumlah"] == 5 and server["deletedAt"] is None and outbox == []
    print("PASS 522-r3: konflik terdeteksi dari version usang, pilihan pengguna tercatat, retry idempoten")

if __name__ == "__main__":
    main()
