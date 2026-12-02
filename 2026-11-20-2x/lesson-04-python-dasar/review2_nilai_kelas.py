# L4 Putaran 2 (server) — Analisis Nilai Kelas
# Kuis baru: nilai=75 -> if>=90? tidak; elif>=70? ya -> hasil "B" (indeks 1).

def kategori_kelas(rata):
    if rata >= 80:
        return "Kelas Sangat Baik"
    elif rata >= 60:
        return "Kelas Baik"
    return "Kelas Perlu Perbaikan"


def analisis(data):
    """data: list (nama, nilai). Mengembalikan (rata, lulus, belum, kategori)."""
    total = 0
    lulus = 0
    for nama, nilai in data:
        total += nilai
        if nilai >= 60:
            lulus += 1
    belum = len(data) - lulus
    rata = total / len(data)
    return rata, lulus, belum, kategori_kelas(rata)


def main():
    data = []
    for i in range(1, 6):
        nama = input(f"Nama siswa ke-{i}: ")
        nilai = int(input(f"Nilai ujian {nama}: "))
        data.append((nama, nilai))
    rata, lulus, belum, kategori = analisis(data)
    print(f"Rata-rata kelas: {rata}")
    print(f"Siswa lulus: {lulus}")
    print(f"Siswa belum lulus: {belum}")
    print(f"Kategori kelas: {kategori}")


if __name__ == "__main__":
    main()


def _tes():
    data = [("A", 85), ("B", 70), ("C", 55), ("D", 90), ("E", 40)]
    rata, lulus, belum, kategori = analisis(data)
    assert rata == 68.0, rata
    assert lulus == 3 and belum == 2
    assert kategori == "Kelas Baik"
    # Kuis: nilai 75 -> "B"
    nilai = 75
    if nilai >= 90:
        hasil = "A"
    elif nilai >= 70:
        hasil = "B"
    else:
        hasil = "C"
    assert hasil == "B"
    print("TES L4 R2: rata-rata 68.0, lulus 3, belum 2, kategori 'Kelas Baik', kuis='B' — semua lulus.")
