"""L18 Putaran 2 — Program Rapor Mini untuk 3 Siswa (reviewId 34).

Seluruh logika dipecah menjadi fungsi kecil, masing-masing satu tugas:
  (1) validasi_nilai(nilai)       — cek nilai di rentang 0-100
  (2) hitung_rata_rata(daftar)    — murni menghitung, tanpa input/print
  (3) tentukan_grade(rata_rata)   — rata-rata -> A/B/C/D/E
  (4) tentukan_kelulusan(rata_rata) — Lulus atau Remedial
  (5) tampilkan_rapor(...)        — hanya mencetak hasil
main() hanya mengatur alur: kumpulkan data, panggil fungsi di atas,
cetak rapor tiap siswa. hitung_rata_rata dan tentukan_grade dipakai
ulang untuk ketiga siswa tanpa menulis ulang rumus yang sama.

Uji: python3 review2_rapor_mini.py
  - Budi  : 85, 90, 88  -> rata-rata 87.67, grade B, Lulus
  - Citra : 55, 60, 58  -> rata-rata 57.67, grade D, Remedial
  - Dewi  : 105, 70, -5, 80 -> 105 dan -5 ditolak validasi,
            nilai valid 70, 80 -> rata-rata 75.0, grade B, Lulus
"""

NILAI_MIN = 0
NILAI_MAX = 100
BATAS_LULUS = 60


def validasi_nilai(nilai):
    """Satu tugas: memeriksa apakah nilai berada di rentang 0-100."""
    return NILAI_MIN <= nilai <= NILAI_MAX


def hitung_rata_rata(daftar_nilai):
    """Satu tugas: murni menghitung rata-rata, tanpa input atau print."""
    return sum(daftar_nilai) / len(daftar_nilai)


def tentukan_grade(rata_rata):
    """Satu tugas: mengubah rata-rata menjadi grade A/B/C/D/E."""
    if rata_rata >= 90:
        return "A"
    elif rata_rata >= 75:
        return "B"
    elif rata_rata >= 60:
        return "C"
    elif rata_rata >= 40:
        return "D"
    else:
        return "E"


def tentukan_kelulusan(rata_rata):
    """Satu tugas: menentukan Lulus atau Remedial dari rata-rata."""
    return "Lulus" if rata_rata >= BATAS_LULUS else "Remedial"


def tampilkan_rapor(nama, rata_rata, grade, status):
    """Satu tugas: hanya mencetak hasil rapor, tanpa menghitung."""
    print(f"--- Rapor {nama} ---")
    print(f"Rata-rata : {rata_rata:.2f}")
    print(f"Grade     : {grade}")
    print(f"Status    : {status}")
    print()


def proses_siswa(nama, nilai_mentah):
    """Alur satu siswa: validasi tiap nilai, lalu pakai fungsi-fungsi
    kecil yang sama untuk menghitung dan menampilkan rapor."""
    nilai_valid = []
    for nilai in nilai_mentah:
        if not validasi_nilai(nilai):
            print(f"[{nama}] Nilai {nilai} tidak valid, ditolak!")
            continue
        nilai_valid.append(nilai)

    rata_rata = hitung_rata_rata(nilai_valid)
    grade = tentukan_grade(rata_rata)
    status = tentukan_kelulusan(rata_rata)
    tampilkan_rapor(nama, rata_rata, grade, status)


def main():
    # Tiga siswa berbeda; rumus rata-rata dan grade tidak ditulis ulang,
    # melainkan dipakai ulang lewat hitung_rata_rata dan tentukan_grade.
    proses_siswa("Budi", [85, 90, 88])          # rata-rata tinggi
    proses_siswa("Citra", [55, 60, 58])         # rata-rata rendah
    proses_siswa("Dewi", [105, 70, -5, 80])     # ada nilai tidak valid


if __name__ == "__main__":
    main()
