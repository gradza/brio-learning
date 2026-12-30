"""Review 522 r2: konflik sinkronisasi offline-first + tombstone + idempotency."""
import copy

def sync(device, server, base_qty, applied_keys, op):
    # Idempotency: retry operasi yang sama tidak diterapkan dua kali.
    if op["key"] in applied_keys:
        return "duplikat-diabaikan"
    applied_keys.add(op["key"])
    d, s = device["stok-1"], server["stok-1"]
    conflict = d["version"] != s["version"] and d["jumlah"] != s["jumlah"]
    if conflict:
        # Gabung delta lokal terhadap basis, bukan menimpa nilai server.
        delta = d["jumlah"] - base_qty
        merged = s["jumlah"] + delta
        riwayat = {"lokal": d["jumlah"], "server": s["jumlah"], "delta_lokal": delta, "hasil": merged}
        for side in (d, s):
            side.update(jumlah=merged, version=max(d["version"], s["version"]) + 1)
        print(f"konflik terdeteksi version lokal={d['version']} riwayat={riwayat}")
    # Tombstone ikut tersinkron.
    for item_id, item in device.items():
        if item["deleted"]:
            server[item_id] = copy.deepcopy(item)
    return "konflik-digabung" if conflict else "bersih"

def main():
    base = {"id": "stok-1", "nama": "Kopi", "jumlah": 10, "version": 1,
            "updatedAt": "2026-12-27T16:30:00+07:00", "deleted": False}
    device = {"stok-1": copy.deepcopy(base),
              "stok-2": {**base, "id": "stok-2", "nama": "Teh", "jumlah": 4}}
    server = copy.deepcopy(device)
    print("sebelum:", device, server)
    device["stok-1"].update(jumlah=13, version=2)   # offline: +3
    server["stok-1"].update(jumlah=8, version=3)    # server: -2, version lebih baru
    device["stok-2"]["deleted"] = True              # hapus offline = tombstone
    keys = set()
    op = {"key": "op-521-uuid-1", "jenis": "sync-stok"}
    hasil = sync(device, server, base_qty=10, applied_keys=keys, op=op)
    retry = sync(device, server, base_qty=10, applied_keys=keys, op=op)  # timeout lalu retry
    print("sesudah device:", device)
    print("sesudah server:", server)
    print("hasil:", hasil, "| retry:", retry)
    assert device["stok-1"]["jumlah"] == server["stok-1"]["jumlah"] == 11  # 8 + delta 3
    assert server["stok-2"]["deleted"] is True
    assert retry == "duplikat-diabaikan"
    print("PASS 522-r2: delta digabung (tidak ada perubahan hilang diam-diam), tombstone tersinkron, retry idempoten")

if __name__ == "__main__":
    main()
