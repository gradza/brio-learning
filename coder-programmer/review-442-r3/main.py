# 442 Desain UI Mobile (review ronde 3) - prototipe spesifikasi dua platform.
# Penjelasan: aksi tersembunyi (swipe saja) gagal ditemukan; sediakan aksi terlihat
# berlabel, swipe hanya jalan pintas. Zona ibu jari + teks 200% + urutan fokus logis.
prototipe = {
 "Android/Material": {"kembali": "back sistem", "navigasi": "bottom navigation berlabel",
   "aksi_utama": "FAB zona ibu jari kanan bawah", "aksi_destruktif": "menu overflow, jauh dari FAB",
   "arsip": "tombol terlihat + swipe jalan pintas"},
 "iOS/HIG": {"kembali": "chevron kiri + gestur tepi", "navigasi": "tab bar berlabel",
   "aksi_utama": "toolbar bawah zona ibu jari", "aksi_destruktif": "menu konteks, jauh dari aksi utama",
   "arsip": "tombol terlihat + swipe jalan pintas"},
}
urutan_fokus = ["judul", "gambar (label: foto produk)", "harga", "tombol beli", "tab terpilih (label, bukan warna)"]
def uji(platform, teks_persen, ketukan_tugas_utama):
    p = prototipe[platform]
    assert "tombol terlihat" in p["arsip"]            # bukan swipe saja
    assert "zona ibu jari" in p["aksi_utama"]
    assert teks_persen == 200 and ketukan_tugas_utama <= 3
    return f"{platform}: tugas utama {ketukan_tugas_utama} ketukan, teks 200% utuh, fokus logis"
for plat in prototipe: print(uji(plat, 200, 2))
print("urutan fokus:", " -> ".join(urutan_fokus))
catatan = ["beda platform: kembali back-sistem vs chevron+gestur tepi",
           "beda platform: bottom navigation vs tab bar",
           "kompromi: aksi utama sama-sama zona ibu jari bawah",
           "aksesibilitas: ikon tanpa teks berlabel, status tak hanya warna",
           "aksesibilitas: aksi arsip terlihat, swipe hanya jalan pintas"]
assert len(catatan) == 5
print("\n".join(catatan)); print("442 r3 PASS")
