# L16 Putaran 2 — Laporan kelas yang lebih kompleks
# Kuis baru: siswa[1]["nilai"][0] = 70 (indeks 1). Data di bawah memakai angka berbeda dari putaran 1.

def rata_rata_siswa(siswa):
    return sum(siswa["nilai"].values()) / len(siswa["nilai"])


def siswa_terbaik(daftar):
    return max(daftar, key=rata_rata_siswa)


def daftar_lulus(daftar, batas=75):
    return [s["nama"] for s in daftar if rata_rata_siswa(s) >= batas]


def tambah_siswa(daftar, nama, nilai, kehadiran):
    daftar.append({"nama": nama, "nilai": nilai, "kehadiran": kehadiran})


siswa_list = [
    {"nama": "Eka", "nilai": {"Matematika": 88, "IPA": 92, "Bahasa Indonesia": 84}, "kehadiran": 28},
    {"nama": "Fajar", "nilai": {"Matematika": 65, "IPA": 70, "Bahasa Indonesia": 68}, "kehadiran": 25},
    {"nama": "Gita", "nilai": {"Matematika": 95, "IPA": 90, "Bahasa Indonesia": 97}, "kehadiran": 30},
    {"nama": "Hadi", "nilai": {"Matematika": 78, "IPA": 82, "Bahasa Indonesia": 74}, "kehadiran": 27},
]

# Ubah satu nilai siswa lama: Fajar Matematika 65 -> 80
for s in siswa_list:
    if s["nama"] == "Fajar":
        s["nilai"]["Matematika"] = 80

# Tambah siswa baru
tambah_siswa(siswa_list, "Intan", {"Matematika": 91, "IPA": 89, "Bahasa Indonesia": 93}, 29)

print("=== Laporan akhir (urut rata-rata tertinggi) ===")
for s in sorted(siswa_list, key=rata_rata_siswa, reverse=True):
    rata = rata_rata_siswa(s)
    status = "Lulus" if rata >= 75 else "Belum Lulus"
    print(f"{s['nama']}: rata-rata {rata:.2f} — {status} (hadir {s['kehadiran']} hari)")

print("\nSiswa terbaik:", siswa_terbaik(siswa_list)["nama"])
print("Daftar lulus (>=75):", daftar_lulus(siswa_list))
print("Daftar lulus (>=85):", daftar_lulus(siswa_list, batas=85))

# --- Verifikasi ---
assert abs(rata_rata_siswa(siswa_list[0]) - 88.0) < 1e-9  # Eka (88+92+84)/3
assert siswa_terbaik(siswa_list)["nama"] == "Gita"
# Fajar: (80+70+68)/3 = 72.67 < 75, jadi TIDAK lulus (asersi awal saya salah hitung)
assert daftar_lulus(siswa_list) == ["Eka", "Gita", "Hadi", "Intan"]
assert daftar_lulus(siswa_list, batas=85) == ["Eka", "Gita", "Intan"]
# Kuis: siswa[1]["nilai"][0] pada data contoh = 70
contoh = [{"nama": "Budi", "nilai": [80, 90]}, {"nama": "Citra", "nilai": [70, 85]}]
assert contoh[1]["nilai"][0] == 70
print("\nTES L16 R2: semua pemeriksaan lulus (terbaik=Gita, lulus 4/5, kuis=70).")
