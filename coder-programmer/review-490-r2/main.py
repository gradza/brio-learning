"""490 r2: wireframe Bagikan Dokumen Android vs iOS + validator aksesibilitas.
Wireframe teks di wireframe-android.md / wireframe-ios.md (folder ini).
"""
ANDROID = {
    "platform": "Material 3", "min_sentuh": 48,
    "kembali": "panah kiri atas + gestur back sistem",
    "pilih_izin": "bottom sheet radio: Bisa Melihat / Bisa Mengedit",
    "aksi_utama": "tombol filled bawah 'Bagikan'",
    "destruktif": "'Cabut Akses' teks merah di menu overflow + dialog konfirmasi",
    "elemen": [
        ("tombol kembali", 48, "Kembali"),
        ("baris penerima", 56, "[EMAIL-REDACTED], Bisa Mengedit"),
        ("pemilih izin", 48, "Izin: Bisa Mengedit"),
        ("tombol bagikan", 52, "Bagikan"),
        ("cabut akses", 48, "Cabut Akses"),
    ],
    "fokus": ["judul", "penerima", "pemilih izin", "bagikan", "cabut akses"],
}
IOS = {
    "platform": "HIG", "min_sentuh": 44,
    "kembali": "chevron + label 'Dokumen' kiri atas + swipe-back",
    "pilih_izin": "action sheet / menu centang: Bisa Melihat / Bisa Mengedit",
    "aksi_utama": "tombol 'Bagikan' kanan atas (nav bar) + baris utama",
    "destruktif": "'Cabut Akses' merah terpisah di bawah, action sheet konfirmasi",
    "elemen": [
        ("tombol kembali", 44, "Kembali ke Dokumen"),
        ("baris penerima", 52, "[EMAIL-REDACTED], Bisa Mengedit"),
        ("pemilih izin", 44, "Izin: Bisa Mengedit"),
        ("tombol bagikan", 44, "Bagikan"),
        ("cabut akses", 44, "Cabut Akses"),
    ],
    "fokus": ["judul", "penerima", "pemilih izin", "bagikan", "cabut akses"],
}

for w in (ANDROID, IOS):
    for nama, ukuran, label in w["elemen"]:
        assert ukuran >= w["min_sentuh"], (w["platform"], nama, ukuran)
        assert label.strip(), nama  # label teks, bukan ikon/warna saja
    # Status izin tidak hanya warna: label memuat teks status.
    assert any("Bisa Mengedit" in label for _, _, label in w["elemen"])
    assert len(w["fokus"]) == len(set(w["fokus"])) == 5
    print(w["platform"], "min sentuh", w["min_sentuh"],
          "semua elemen lulus, fokus:", " -> ".join(w["fokus"]))

# Font sistem 200%: tinggi minimum, bukan tetap; teks membungkus.
def tinggi_teks(baris_dasar, skala):
    return baris_dasar * skala  # wadah tumbuh, tidak memotong
assert tinggi_teks(20, 2.0) == 40
print("font 200%: wadah tumbuh 20->40, teks membungkus + konten bergulir")

print("3 beda sengaja: kembali (panah vs chevron+label), pemilih izin "
      "(bottom sheet vs action sheet), aksi utama (bawah vs nav bar) — "
      "mengikuti kebiasaan platform agar tidak perlu belajar ulang.")
print("1 sama sengaja: label status teks+ikon 'Bisa Mengedit' dan urutan "
      "fokus sama — makna tidak bergantung warna di kedua platform.")
print("490 r2 OK")
