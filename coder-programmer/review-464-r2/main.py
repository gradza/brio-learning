# 464 Feed hibrida read path (review ronde 2): fanout-on-write untuk 400
# akun biasa (inbox 300 ID) + fanout-on-read untuk 15 selebritas
# (30 terbaru per selebritas), halaman 20, target p95 < 300ms.
import time
from collections import Counter

HALAMAN = 20
CAP_PER_PENULIS = 5

def buat_post(pid, penulis, skor, **flag):
    return {"id": pid, "penulis": penulis, "skor": skor,
            "hapus": flag.get("hapus", False), "bisu": flag.get("bisu", False),
            "dilihat": flag.get("dilihat", False)}

# Inbox: 300 ID dari akun biasa (400 diikuti, 100 belum posting).
inbox = [buat_post(i, f"biasa-{i}", skor=1000 + i) for i in range(1, 301)]
# Selebritas: 15 x 30 terbaru.
seleb = {f"seleb-{j}": [buat_post(10000 + j * 100 + k, f"seleb-{j}", skor=2000 + k)
                         for k in range(30)] for j in range(1, 16)}
# Tandai filter pada inbox (disjoin): 10 hapus, 25 dilihat, 2 penulis dibisukan.
for p in inbox[:10]:
    p["hapus"] = True
for p in inbox[10:35]:
    p["dilihat"] = True
for p in inbox[35:37]:
    p["bisu"] = True

maks_kandidat = 300 + 15 * 30
print(f"ikuti 400 biasa + 15 selebritas; kandidat maksimum = 300 + 15*30 = {maks_kandidat}")
assert maks_kandidat == 750

def gabung(inbox_posts, celeb_posts):
    """Gabung + dedup + filter + ranking + batas per penulis."""
    unik = {}
    for p in inbox_posts + celeb_posts:  # dedup by id (retry/duplikat fetch)
        unik.setdefault(p["id"], p)
    lolos = [p for p in unik.values()
             if not (p["hapus"] or p["bisu"] or p["dilihat"])]
    lolos.sort(key=lambda p: (p["skor"], p["id"]), reverse=True)
    hasil, hitung = [], Counter()
    for p in lolos:  # batas per penulis agar satu akun tidak membanjiri feed
        if hitung[p["penulis"]] < CAP_PER_PENULIS:
            hasil.append(p); hitung[p["penulis"]] += 1
    return hasil, len(unik), len(lolos)

semua_seleb = [p for posts in seleb.values() for p in posts]
# Simulasikan 20 duplikat akibat retry fetch selebritas.
ranked, n_unik, n_lolos = gabung(inbox, semua_seleb + semua_seleb[:20])
print(f"mentah={300 + 470} unik={n_unik} lolos filter={n_lolos} sesudah cap penulis={len(ranked)}")
assert n_unik == 750 and n_lolos == 750 - 37 and len(ranked) == 263 + 15 * 5
assert all(not (p["hapus"] or p["bisu"] or p["dilihat"]) for p in ranked)
assert max(Counter(p["penulis"] for p in ranked).values()) == CAP_PER_PENULIS
assert ranked == sorted(ranked, key=lambda p: (p["skor"], p["id"]), reverse=True)

# Cursor pagination: cursor = skor:id item terakhir; anti duplikat/hilang.
def halaman_berikut(ranked_list, cursor=None, ukuran=HALAMAN):
    mulai = 0
    if cursor is not None:
        skor, pid = (int(x) for x in cursor.split(":"))
        mulai = next(i for i, p in enumerate(ranked_list)
                     if (p["skor"], p["id"]) == (skor, pid)) + 1
    page = ranked_list[mulai:mulai + ukuran]
    cursor_baru = f"{page[-1]['skor']}:{page[-1]['id']}" if page else None
    return page, cursor_baru

pages, cursor = [], None
for _ in range(3):
    page, cursor = halaman_berikut(ranked, cursor)
    assert len(page) == HALAMAN
    pages.append(page)
gabungan = [p["id"] for page in pages for p in page]
assert len(gabungan) == len(set(gabungan)) == 60
assert gabungan == [p["id"] for p in ranked[:60]]  # tidak ada yang hilang/terlewat
print(f"3 halaman x {HALAMAN}: 60 ID unik, urut persis ranking, cursor akhir={cursor}")

# Timeout selebritas 150ms: satu selebritas lambat dilewati (fallback),
# halaman tetap penuh dari inbox + 14 selebritas lain.
latensi_seleb = {nama: 80 + j * 3 for j, nama in enumerate(seleb)}
latensi_seleb["seleb-15"] = 220  # > batas 150ms
tepat_waktu = [p for nama, posts in seleb.items()
               if latensi_seleb[nama] <= 150 for p in posts]
ranked_fallback, unik_fb, _ = gabung(inbox, tepat_waktu)
page_fb, _ = halaman_berikut(ranked_fallback)
print(f"timeout seleb-15 (220ms > 150ms): kandidat unik={unik_fb}, "
      f"halaman fallback tetap {len(page_fb)} item (degraded, bukan error)")
assert unik_fb == 720 and len(page_fb) == HALAMAN
assert all(p["penulis"] != "seleb-15" for p in ranked_fallback)

# Banjir 100 postingan satu penulis: cap menahan dominasi.
banjir = [buat_post(90000 + i, "banjir", skor=9999 - i) for i in range(100)]
ranked_banjir, _, _ = gabung(inbox, banjir)
n_banjir = sum(1 for p in ranked_banjir if p["penulis"] == "banjir")
page_banjir, _ = halaman_berikut(ranked_banjir)
print(f"banjir 100 postingan: lolos cap={n_banjir}, di halaman pertama="
      f"{sum(1 for p in page_banjir if p['penulis'] == 'banjir')}")
assert n_banjir == CAP_PER_PENULIS

# p95 waktu gabung lokal (750 kandidat) + anggaran latensi layanan.
durasi = []
for _ in range(200):
    t0 = time.perf_counter()
    gabung(inbox, semua_seleb)
    durasi.append((time.perf_counter() - t0) * 1000)
durasi.sort()
p95 = durasi[int(0.95 * len(durasi)) - 1]
anggaran = 40 + 150 + 10  # inbox + selebritas paralel (dibatasi timeout) + ranking
print(f"p95 gabung lokal={p95:.2f}ms; anggaran read path={anggaran}ms (target p95<300ms)")
assert p95 < 300 and anggaran < 300
print("Kesimpulan: hibrida membatasi kerja baca ke maks 750 kandidat; akun "
      "biasa murah via inbox, selebritas tidak meledakkan fanout tulis, dan "
      "timeout per selebritas membuat ekor latensi terkendali.")
print("OK 464 r2 kandidat maks 750, halaman 20 cursor bersih, timeout fallback, cap banjir")
