"""Audit layar formulir mobile: target sentuh >=48dp, label, kontras WCAG."""

ELEMEN = [
    # nama, lebar_dp, tinggi_dp, label_pembaca_layar, warna_teks, warna_latar
    ("tombol_kirim", 320, 48, "Kirim formulir", "#ffffff", "#1d4ed8"),
    ("ikon_tutup", 32, 32, "", "#111111", "#ffffff"),
    ("tautan_bantuan", 120, 28, "Bantuan", "#9ca3af", "#ffffff"),
    ("checkbox_setuju", 24, 24, "Setuju syarat", "#111111", "#ffffff"),
    ("input_nama", 320, 52, "Nama lengkap", "#111111", "#ffffff"),
]

def luminansi(hexw):
    rgb = [int(hexw[i:i+2], 16) / 255 for i in (1, 3, 5)]
    rgb = [c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4 for c in rgb]
    return 0.2126 * rgb[0] + 0.7152 * rgb[1] + 0.0722 * rgb[2]

def kontras(a, b):
    la, lb = sorted([luminansi(a), luminansi(b)], reverse=True)
    return (la + 0.05) / (lb + 0.05)

masalah = []
for nama, w, h, label, teks, latar in ELEMEN:
    if min(w, h) < 48:
        masalah.append(f"{nama}: target {w}x{h}dp < 48dp -> perbesar area sentuh (padding) ke >=48dp")
    if not label:
        masalah.append(f"{nama}: tanpa label pembaca layar -> tambah semanticsLabel")
    k = kontras(teks, latar)
    print(f"{nama:16s} {w}x{h}dp kontras {k:.2f}:1 label={'ada' if label else 'TIDAK ADA'}")
    if k < 4.5:
        masalah.append(f"{nama}: kontras {k:.2f}:1 < 4.5:1 -> gelapkan teks")
print("\nmasalah ditemukan:")
[print(" -", m) for m in masalah]
assert len(masalah) >= 3
print("442 OK audit menemukan >=3 masalah (target kecil, label hilang, kontras rendah) + perbaikannya")
