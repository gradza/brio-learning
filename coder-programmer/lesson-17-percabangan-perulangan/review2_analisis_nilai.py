"""L17 Putaran 2 — Analisis Nilai Kelas Tanpa Batas (reviewId 33).

Program meminta nilai siswa satu per satu (0-100) memakai while sampai
pengguna mengetik -1 untuk berhenti. Nilai di luar 0-100 (selain -1)
diabaikan dengan pesan dan continue. Setiap nilai valid dikategorikan
dengan if-elif-else: A (>=90), B (>=75), C (>=60), D (>=40), E (<40).
Di akhir dicetak: jumlah tiap kategori, rata-rata, nilai tertinggi dan
terendah, jumlah lulus (>=60), dan persentase kelulusan.

Uji: printf '95\n82\n70\n55\n30\n105\n-5\n88\n-1\n' | python3 review2_analisis_nilai.py
Hasil benar: 6 nilai valid, rata-rata 70.0, tertinggi 95, terendah 30,
A=1, B=2, C=1, D=1, E=1, lulus 4 siswa (66.67%).
"""

KATEGORI = ("A", "B", "C", "D", "E")


def kategori_nilai(nilai):
    """Kategorikan satu nilai valid dengan if-elif-else."""
    if nilai >= 90:
        return "A"
    elif nilai >= 75:
        return "B"
    elif nilai >= 60:
        return "C"
    elif nilai >= 40:
        return "D"
    else:
        return "E"


def main():
    hitung = {k: 0 for k in KATEGORI}
    nilai_valid = []

    while True:
        try:
            nilai = int(input("Masukkan nilai (0-100, -1 untuk berhenti): "))
        except ValueError:
            print("Nilai tidak valid, diabaikan!")
            continue

        if nilai == -1:
            break

        if nilai < 0 or nilai > 100:
            print("Nilai tidak valid, diabaikan!")
            continue

        nilai_valid.append(nilai)
        hitung[kategori_nilai(nilai)] += 1

    if not nilai_valid:
        print("Belum ada data nilai.")
        return

    total = sum(nilai_valid)
    rata_rata = total / len(nilai_valid)
    lulus = sum(1 for n in nilai_valid if n >= 60)
    persen_lulus = lulus / len(nilai_valid) * 100

    print("--- Hasil Analisis ---")
    print(f"Jumlah nilai valid : {len(nilai_valid)}")
    for k in KATEGORI:
        print(f"Kategori {k} : {hitung[k]}")
    print(f"Rata-rata          : {rata_rata}")
    print(f"Nilai tertinggi    : {max(nilai_valid)}")
    print(f"Nilai terendah     : {min(nilai_valid)}")
    print(f"Jumlah lulus       : {lulus} siswa ({persen_lulus:.2f}%)")


if __name__ == "__main__":
    main()
