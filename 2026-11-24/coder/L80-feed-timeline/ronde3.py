"""L80 Ronde 3 — latihan BARU: pagination timeline (cursor) + hitung biaya fan-out."""
from collections import defaultdict
# Timeline sudah berisi 25 postingan (simulasi), pagination 10 per halaman dengan cursor
timeline = list(range(25, 0, -1))  # pid 25 (terbaru) .. 1
def halaman(cursor=None, limit=10):
    awal = 0 if cursor is None else timeline.index(cursor) + 1
    potong = timeline[awal:awal + limit]
    cursor_baru = potong[-1] if len(potong) == limit and awal + limit < len(timeline) else None
    return potong, cursor_baru
h1, c1 = halaman(None, 10); h2, c2 = halaman(c1, 10); h3, c3 = halaman(c2, 10)
print(f"Halaman 1: {h1} cursor={c1}")
print(f"Halaman 2: {h2} cursor={c2}")
print(f"Halaman 3: {h3} cursor={c3}")
assert h1 == list(range(25, 15, -1)) and h2 == list(range(15, 5, -1)) and h3 == list(range(5, 0, -1))
assert c3 is None and len(h1) + len(h2) + len(h3) == 25
# Biaya fan-out: 1 postingan x N follower = N tulis
for n in (100, 10000, 1000000):
    print(f"1 postingan ke {n:,} follower = {n:,} tulis fan-out")
print("PASS Ronde 3: pagination cursor 25 postingan + biaya fan-out terhitung.")
