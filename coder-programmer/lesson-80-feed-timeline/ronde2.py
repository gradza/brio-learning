"""L80 Ronde 2 — latihan BARU: fan-out on READ (bandingan) + urutan kronologis gabungan."""
from collections import defaultdict
# Model fan-out on READ: tidak ada salinan; timeline dibaca dari postingan yang diikuti
postingan = []  # (pid, penulis, teks, waktu)
follow = {'ani': {'budi', 'citra'}, 'budi': {'citra'}, 'dewi': {'ani', 'budi', 'citra'}}
def posting(penulis, teks, waktu):
    postingan.append((len(postingan) + 1, penulis, teks, waktu))
def timeline_read(pengguna):
    diikuti = follow.get(pengguna, set()) | {pengguna}
    tl = [p for p in postingan if p[1] in diikuti]
    return sorted(tl, key=lambda p: -p[3])  # terbaru dulu
posting('citra', 'C1', 1); posting('budi', 'B1', 2); posting('citra', 'C2', 3); posting('ani', 'A1', 4)
tl_ani = timeline_read('ani')
print("Timeline ani (fan-out on read, terbaru dulu):", [(p[2], p[3]) for p in tl_ani])
assert [p[2] for p in tl_ani] == ['A1', 'C2', 'B1', 'C1']
print("""
Perbandingan:
- Fan-out on WRITE: baca timeline cepat (sudah jadi), tapi tulis mahal & timeline bisa basi saat unfollow.
- Fan-out on READ: tulis murah (1 baris), tapi baca mahal (gabung + urutkan tiap buka timeline).
- Pilihan tergantung rasio baca:tulis — media sosial baca >> tulis, jadi fan-out on write (hybrid) menang.
""")
print("PASS Ronde 2: fan-out on read + urutan kronologis benar; perbandingan didokumentasi.")
