# 435 - INP/konten dinamis: simulasi logika chunking (review ronde 2)
# KEJUJURAN PENGGANTI: DevTools/Lighthouse TIDAK dijalankan di sini. Ini simulasi
# logika chunking di Python + artefak HTML/JS (index.html, app.js) yang menerapkan
# pola yang sama di browser. Angka ms adalah model biaya per item, bukan pengukuran INP asli.
from pathlib import Path

CHUNK = 50
BIAYA_PER_ITEM_MS = 0.05          # model: biaya render 1 item
ITEMS = [{"id": i, "nama": f"item-{i}"} for i in range(2000)]

def filter_items(kata_kunci):
    return [it for it in ITEMS if kata_kunci in it["nama"]]

def render_buruk(kata_kunci):
    # Satu tugas sinkron untuk semua item hasil filter.
    hasil = filter_items(kata_kunci)
    return {"ids": [it["id"] for it in hasil],
            "ukuran_chunk": [len(hasil)],
            "long_task_maks_ms": len(hasil) * BIAYA_PER_ITEM_MS}

def render_baik(kata_kunci):
    # Chunk <= 50 item, yield di antara chunk (di browser: skeleton + DocumentFragment).
    hasil = filter_items(kata_kunci)
    ids, ukuran = [], []
    for i in range(0, len(hasil), CHUNK):
        potongan = hasil[i:i + CHUNK]
        ukuran.append(len(potongan))
        ids.extend(it["id"] for it in potongan)
        # yield ke browser di sini pada versi JS (scheduler.yield/rAF)
    return {"ids": ids, "ukuran_chunk": ukuran,
            "long_task_maks_ms": max(ukuran) * BIAYA_PER_ITEM_MS}

for kata in ["", "item-1"]:
    buruk, baik = render_buruk(kata), render_baik(kata)
    print(f"filter={kata!r}: item={len(baik['ids'])}, chunk baik={len(baik['ukuran_chunk'])} "
          f"(maks {max(baik['ukuran_chunk'])} item), long-task maks buruk="
          f"{buruk['long_task_maks_ms']:.1f} ms -> baik={baik['long_task_maks_ms']:.1f} ms")
    assert buruk["ids"] == baik["ids"]                    # jumlah & urutan item sama
    assert all(u <= 50 for u in baik["ukuran_chunk"])     # chunk tidak pernah > 50
    assert baik["long_task_maks_ms"] < buruk["long_task_maks_ms"]  # long task maksimum turun

baik_semua = render_baik("")
assert len(baik_semua["ids"]) == 2000
assert len(baik_semua["ukuran_chunk"]) == 40              # 2000 / 50
assert baik_semua["long_task_maks_ms"] == 2.5             # 50 * 0.05 ms (model)
assert render_buruk("")["long_task_maks_ms"] == 100.0      # 2000 * 0.05 ms (model)

# Artefak browser menerapkan pola yang sama.
html = Path(__file__).with_name("index.html").read_text(encoding="utf-8")
js = Path(__file__).with_name("app.js").read_text(encoding="utf-8")
assert "height: 480px" in html and "skeleton" in html      # skeleton tinggi tetap
assert "DocumentFragment" in js and "CHUNK = 50" in js
assert "scheduler.yield" in js and "requestAnimationFrame" in js
assert "renderBuruk" in js and "renderBaik" in js
print("Catatan jujur: DevTools/Lighthouse tidak dijalankan; ini simulasi logika + artefak HTML/JS.")
print("435 OK: semua assert lulus.")
