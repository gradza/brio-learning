# L4 Putaran 3 (server) — Penilaian Kelas
# Kuis baru: nilai=85, if>=60 dicek DULU -> "Lulus" (indeks 0).
# elif >=80 tidak pernah tercapai karena kondisi pertama sudah benar.

def predikat(rata):
    if rata >= 80:
        return "Sangat Baik"
    elif rata >= 70:
        return "Baik"
    elif rata >= 60:
        return "Cukup"
    return "Perlu Perbaikan"


def nilai_kelas(nilai_list):
    total = sum(nilai_list)
    rata = total / len(nilai_list)
    lulus = sum(1 for n in nilai_list if n >= 60)
    belum = len(nilai_list) - lulus
    return nilai_list, total, rata, lulus, belum, predikat(rata)


def main():
    nilai_list = []
    for i in range(1, 6):
        nilai_list.append(int(input(f"Nilai ujian ke-{i} (0-100): ")))
    daftar, total, rata, lulus, belum, kat = nilai_kelas(nilai_list)
    print(f"Daftar nilai: {daftar}")
    print(f"Total: {total}")
    print(f"Rata-rata: {rata}")
    print(f"Lulus: {lulus}, Belum lulus: {belum}")
    print(f"Predikat kelas: {kat}")


if __name__ == "__main__":
    main()


def _tes():
    # Uji 1: 85,72,55,90,48 -> total 350, rata 70.0, lulus 3, belum 2, 'Baik'
    assert nilai_kelas([85, 72, 55, 90, 48]) == ([85, 72, 55, 90, 48], 350, 70.0, 3, 2, "Baik")
    # Uji 2 (tantangan): 95,88,92,81,90 -> total 446, rata 89.2, lulus 5, 'Sangat Baik'
    assert nilai_kelas([95, 88, 92, 81, 90]) == ([95, 88, 92, 81, 90], 446, 89.2, 5, 0, "Sangat Baik")
    # Kuis: kondisi pertama yang benar yang dipakai
    nilai = 85
    if nilai >= 60:
        hasil = "Lulus"
    elif nilai >= 80:
        hasil = "Lulus dengan baik"
    else:
        hasil = "Belum lulus"
    assert hasil == "Lulus"
    print("TES L4 R3: (70.0, 3 lulus, 'Baik') dan (89.2, 5 lulus, 'Sangat Baik'), kuis='Lulus' — semua lulus.")
