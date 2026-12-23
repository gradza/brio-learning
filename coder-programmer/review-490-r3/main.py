"""490 r3: checkout Android vs iOS, kontras WCAG nyata, 5 keputusan.
Wireframe + tabel di KEPUTUSAN.md folder ini.
"""
def luminansi(rgb):
    def kanal(c):
        c = c / 255
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = rgb
    return 0.2126 * kanal(r) + 0.7152 * kanal(g) + 0.0722 * kanal(b)

def kontras(a, b):
    la, lb = luminansi(a), luminansi(b)
    hi, lo = max(la, lb), min(la, lb)
    return (hi + 0.05) / (lo + 0.05)

pasangan = [
    ("teks utama #1A1A1A di putih", (26,26,26), (255,255,255)),
    ("teks tombol putih di biru #0B57D0", (255,255,255), (11,87,208)),
    ("teks error #B3261E di putih", (179,38,30), (255,255,255)),
    ("teks abu muda #9AA0A6 di putih (ditolak)", (154,160,166), (255,255,255)),
]
for nama, fg, bg in pasangan:
    k = kontras(fg, bg)
    print(f"{nama}: kontras {k:.2f}:1 {'LULUS>=4,5' if k>=4.5 else 'GAGAL'}")
assert kontras((26,26,26),(255,255,255)) >= 4.5
assert kontras((255,255,255),(11,87,208)) >= 4.5
assert kontras((154,160,166),(255,255,255)) < 4.5  # contoh yang direvisi

for platform, minimum, elemen in [
    ("Android Material", 48, [("kembali",48),("metode bayar",56),
                               ("promo",48),("bayar",52)]),
    ("iOS HIG", 44, [("kembali",44),("metode bayar",52),
                      ("promo",44),("bayar",50)]),
]:
    assert all(u >= minimum for _, u in elemen)
    print(platform, "target sentuh semua >=", minimum)
print("error tidak hanya warna: ikon (!) + teks 'Kode promo kedaluwarsa'")
print("font 200%: tinggi minimum + bungkus teks + gulir, di kedua versi")
print("3 risiko skenario: satu tangan (tombol bayar jauh di atas), "
      "penglihatan rendah (abu muda gagal kontras), cahaya terang "
      "(error hanya merah). Revisi: tombol bayar sticky bawah, teks "
      "diganti #1A1A1A, error ikon+teks.")
print("490 r3 OK")
