# L16 Putaran 3 — Laporan kelas dengan kelas, status kelulusan, dan juara
# Kuis baru: list bersifat mutable — tambah_nilai mengubah list di luar fungsi,
# jadi print(nilai) = [80, 90, 100] (indeks 1). Data siswa di bawah berbeda dari R2.

def rata_rata_siswa(siswa):
    nilai = siswa["nilai"]
    if not nilai:
        return 0
    return sum(nilai.values()) / len(nilai)


def status_kelulusan(siswa):
    return "Lulus" if rata_rata_siswa(siswa) >= 75 else "Remedial"


def tambah_siswa(daftar, nama, kelas, nilai):
    daftar.append({"nama": nama, "kelas": kelas, "nilai": nilai})


def cari_juara(daftar):
    return max(daftar, key=rata_rata_siswa)


daftar_siswa = [
    {"nama": "Joko", "kelas": "10A", "nilai": {"Matematika": 82, "Bahasa Indonesia": 76, "IPA": 88}},
    {"nama": "Kirana", "kelas": "10A", "nilai": {"Matematika": 94, "Bahasa Indonesia": 91, "IPA": 96}},
    {"nama": "Lukman", "kelas": "10B", "nilai": {"Matematika": 68, "Bahasa Indonesia": 72, "IPA": 70}},
    {"nama": "Maya", "kelas": "10B", "nilai": {"Matematika": 85, "Bahasa Indonesia": 89, "IPA": 83}},
]


def cetak_laporan(daftar):
    for s in daftar:
        print(f"{s['nama']} ({s['kelas']}): rata-rata {rata_rata_siswa(s):.2f} — {status_kelulusan(s)}")


print("=== Laporan awal ===")
cetak_laporan(daftar_siswa)

tambah_siswa(daftar_siswa, "Nadia", "10A", {"Matematika": 90, "Bahasa Indonesia": 87, "IPA": 92})
print("\n=== Laporan setelah tambah Nadia ===")
cetak_laporan(daftar_siswa)

juara = cari_juara(daftar_siswa)
print(f"\nJuara kelas: {juara['nama']} dengan rata-rata {rata_rata_siswa(juara):.2f}")

# Uji siswa dengan dict nilai kosong — tidak boleh error
kosong = {"nama": "Uji", "kelas": "10C", "nilai": {}}
assert rata_rata_siswa(kosong) == 0
assert status_kelulusan(kosong) == "Remedial"
print("Uji nilai kosong: rata-rata 0, status Remedial — tidak error.")

# --- Verifikasi ---
assert abs(rata_rata_siswa(daftar_siswa[1]) - 93.66666666666667) < 1e-9  # Kirana
assert cari_juara(daftar_siswa)["nama"] == "Kirana"
assert status_kelulusan(daftar_siswa[2]) == "Remedial"  # Lukman 70
assert len(daftar_siswa) == 5
# Kuis: mutabilitas list
def tambah_nilai(daftar, nilai_baru):
    daftar.append(nilai_baru)
nilai = [80, 90]
tambah_nilai(nilai, 100)
assert nilai == [80, 90, 100]
print("TES L16 R3: semua pemeriksaan lulus (juara=Kirana 93.67, Lukman Remedial, kuis=[80,90,100]).")
