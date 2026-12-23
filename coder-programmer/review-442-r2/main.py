# 442 Desain UI Mobile (review ronde 2) - dua varian spesifikasi + audit aksesibilitas.
# Penjelasan: Material dan HIG berbeda model mental (back, tab, aksi utama); target
# sentuh <48dp, label hanya-warna, dan teks 200% adalah kegagalan aksesibilitas umum.
varian = {
 "Material (Android)": {"navigasi": "bottom navigation + label", "kembali": "tombol back sistem/kiri atas",
   "aksi_utama": "FAB kanan bawah", "safe_area": "status bar inset", "terpilih": "ikon terisi + label tebal"},
 "HIG (iOS)": {"navigasi": "tab bar bawah", "kembali": "chevron kiri atas + gestur tepi kiri",
   "aksi_utama": "tombol toolbar kanan atas", "safe_area": "home indicator inset", "terpilih": "ikon terisi + label, bukan warna saja"},
}
elemen = [  # nama, lebar dp, tinggi dp, label pembaca layar, hanya_warna
 ("tombol beli", 120, 48, "Beli tiket", False), ("ikon favorit", 48, 48, "Tambah favorit", False),
 ("chip filter", 64, 32, "Filter konser", False), ("tab terpilih", 56, 49, "Beranda, terpilih", True),
]
def audit(elems, skala_teks=1.0):
    masalah = []
    for nama, w, h, label, warna in elems:
        if min(w, h) < 48: masalah.append(f"{nama}: target {min(w,h)}dp < 48dp")
        if not label: masalah.append(f"{nama}: tanpa label pembaca layar")
        if warna: masalah.append(f"{nama}: status hanya warna")
        if skala_teks >= 2 and h < 56: masalah.append(f"{nama}: teks 200% berpotensi tumpang tindih (tinggi {h}dp)")
    return masalah
sebelum = audit(elemen, 2.0)
# Revisi: chip 48dp, tab pakai label+ikon (bukan warna saja), tinggi fleksibel min 56
revisi = [("tombol beli",120,56,"Beli tiket",False),("ikon favorit",48,56,"Tambah favorit",False),
          ("chip filter",64,56,"Filter konser",False),("tab terpilih",56,56,"Beranda, terpilih",False)]
sesudah = audit(revisi, 2.0)
print("perbedaan platform:")
for k in varian["Material (Android)"]:
    print(f"  {k}: {varian['Material (Android)'][k]} | {varian['HIG (iOS)'][k]}")
print("masalah sebelum:", sebelum); print("masalah sesudah:", sesudah)
assert len(varian["Material (Android)"]) == 5
assert len(sebelum) >= 3 and sesudah == []
print("442 r2 PASS: 5 perbedaan platform, audit menemukan masalah, revisi bersih di teks 200%")
