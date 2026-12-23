"""Simulasi daftar 1.000 item: eager (semua dibangun) vs builder (lazy, jendela tampak)."""

def eager(n):
    return [{"id": i, "gambar_kb": 800} for i in range(n)]  # gambar penuh semua

def builder(n, posisi_scroll, jendela=12, cache=6):
    awal = max(0, posisi_scroll - cache)
    akhir = min(n, posisi_scroll + jendela + cache)
    return [{"id": i, "gambar_kb": 40} for i in range(awal, akhir)]  # thumbnail kecil

semua = eager(1000)
tampak = builder(1000, posisi_scroll=500)
mem_eager = sum(x["gambar_kb"] for x in semua)
mem_lazy = sum(x["gambar_kb"] for x in tampak)
print(f"eager : {len(semua)} item dibangun, gambar {mem_eager} KB")
print(f"builder: {len(tampak)} item dibangun (jendela+cache), thumbnail {mem_lazy} KB")
assert len(tampak) == 24 and mem_lazy < mem_eager / 100
# Frame budget 60fps = 16.7ms; bangun item mahal di main thread = jank.
def frame_ms(item_dibangun, ms_per_item=0.05):
    return item_dibangun * ms_per_item
print(f"frame eager {frame_ms(1000):.1f}ms (jank) vs builder {frame_ms(len(tampak)):.2f}ms (budget 16.7ms)")
assert frame_ms(len(tampak)) < 16.7 < frame_ms(1000)
print("441 OK builder+thumbnail: item dibangun saat dibutuhkan di sekitar area terlihat")
