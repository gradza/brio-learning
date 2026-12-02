"""L80 Ronde 1 — Feed & Timeline (latihan Space): fan-out on write, 5 pengguna, posting 3x."""
from collections import defaultdict
# relasi follow: follower -> yang diikuti
follow = {
    'ani': {'budi', 'citra'},
    'budi': {'citra'},
    'citra': set(),
    'dewi': {'ani', 'budi', 'citra'},
    'eko': {'ani'},
}
pengguna = ['ani', 'budi', 'citra', 'dewi', 'eko']
timeline = defaultdict(list)   # fan-out on write: salinan postingan di tiap follower
postingan = []
def buat_postingan(penulis, teks):
    pid = len(postingan) + 1
    postingan.append((pid, penulis, teks))
    # fan-out: tulis ke timeline penulis + semua follower-nya
    penerima = [penulis] + [u for u in pengguna if penulis in follow.get(u, set())]
    for u in penerima:
        timeline[u].append(pid)
    return pid
# 1 pengguna posting 3x: citra posting 3x
for i in (1, 2, 3):
    buat_postingan('citra', f'Postingan citra #{i}')
print("Postingan citra: 3x.")
for u in ('ani', 'dewi'):
    tl = [p for p in postingan if p[0] in timeline[u]]
    print(f"Timeline {u}: {[(pid, teks) for pid, _, teks in tl]}")
    assert len(tl) == 3, (u, len(tl))
# budi juga follow citra -> 3; eko tidak follow citra -> 0
assert len([p for p in postingan if p[0] in timeline['budi']]) == 3
assert len([p for p in postingan if p[0] in timeline['eko']]) == 0
print("Timeline ani/dewi/budi masing-masing 3 postingan citra; eko 0 (tidak follow).")
print("""
BILA PENGGUNA PUNYA 1 JUTA FOLLOWER (3 kalimat):
1. Fan-out on write menjadi mahal: satu postingan harus menulis 1 juta salinan sekaligus, membebani write path dan memperlambat posting.
2. Solusi umum: pengguna sangat populer ("celebrity") dikecualikan dari fan-out — postingannya TIDAK disalin, melainkan dibaca langsung (fan-out on read / hybrid) saat follower membuka timeline.
3. Akibatnya timeline follower adalah gabungan: postingan biasa (sudah di-fan-out) + postingan selebriti (diambil saat baca lalu digabung dan diurutkan berdasarkan waktu).
""")
print("PASS Ronde 1: fan-out on write 5 pengguna + posting 3x + cek 2 follower benar.")
