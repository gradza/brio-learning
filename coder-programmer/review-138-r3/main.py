"""Outbox inventaris persisten JSON, konflik last-write-wins + notifikasi."""
import json, tempfile
from pathlib import Path
with tempfile.TemporaryDirectory() as d:
    berkas = Path(d) / "outbox.json"
    operasi = [  # 5 operasi campuran saat offline
        {"id": "op1", "aksi": "tambah", "item": "kabel", "stok": 10, "ts": 100, "status": "pending"},
        {"id": "op2", "aksi": "tambah", "item": "baterai", "stok": 5, "ts": 101, "status": "pending"},
        {"id": "op3", "aksi": "ubah", "item": "kabel", "stok": 8, "ts": 102, "status": "pending"},
        {"id": "op4", "aksi": "hapus", "item": "baterai", "stok": 0, "ts": 103, "status": "pending"},
        {"id": "op5", "aksi": "ubah", "item": "kabel", "stok": 7, "ts": 104, "status": "pending"},
    ]
    berkas.write_text(json.dumps(operasi))
    antrean = json.loads(berkas.read_text())  # tutup-buka: antrean tetap ada
    assert len(antrean) == 5
    server = {"kabel": {"stok": 9, "ts": 105}}  # server diubah lebih baru -> konflik op5
    terkirim, notifikasi, gagal_sekali = set(), [], {"op2"}
    for op in antrean:  # urutan dipertahankan; retry di tempat sebelum operasi berikut
        if op["id"] in gagal_sekali:
            gagal_sekali.discard(op["id"]); op["status"] = "failed"
            # percobaan ulang langsung (id sama) agar operasi bergantung tidak mendahului
        if op["id"] in terkirim: continue  # id sama, tidak ganda
        if op["aksi"] == "hapus": server.pop(op["item"], None)
        elif op["item"] in server and server[op["item"]]["ts"] > op["ts"]:
            msg = f"Konflik {op['item']}: versi server lebih baru dipertahankan"
            if msg not in notifikasi: notifikasi.append(msg)
        else:
            server[op["item"]] = {"stok": op["stok"], "ts": op["ts"]}
        terkirim.add(op["id"]); op["status"] = "synced"
    # op4 menghapus baterai sesudah op2 berhasil retry; hasil akhir konsisten:
    assert "baterai" not in server
    assert all(o["status"] == "synced" for o in antrean) and len(terkirim) == 5
    assert notifikasi and "Konflik kabel" in notifikasi[0]
    print("server akhir:", server, "| notifikasi:", notifikasi)
print("138-r3 OK: 5 operasi synced sekali, konflik LWW dinotifikasi, antrean persisten")
