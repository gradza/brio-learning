"""L17 Putaran 3 — Analisis Nilai Kelas (reviewId 50).

Minta nilai satu per satu (0-100) dengan while sampai pengguna mengetik -1.
Nilai di luar 0-100 (kecuali -1) ditolak dengan pesan dan tidak dihitung.
Kategori (if-elif-else): >=90 = A (Sangat Baik), 75-89 = B (Baik),
60-74 = C (Cukup), <60 = D (Remedial).
Di akhir cetak rata-rata, nilai tertinggi/terendah, jumlah lulus (>=60),
dan jumlah tiap kategori. Jika tidak ada nilai valid: pesan khusus.

Uji: printf '95\n82\n70\n55\n105\n-5\n88\n-1\n' | python3 review3_analisis_nilai.py
Uji kosong: printf -- '-1\n' | python3 review3_analisis_nilai.py
"""


def kategori_nilai(nilai):
    """Satu tugas: nilai valid (0-100) -> kategori A/B/C/D."""
    if nilai >= 90:
        return "A"
    elif nilai >= 75:
        return "B"
    elif nilai >= 60:
        return "C"
    else:
        return "D"


def main():
    jumlah_valid = 0
    total = 0
    tertinggi = None
    terendah = None
    jumlah_lulus = 0
    kategori = {"A": 0, "B": 0, "C": 0, "D": 0}

    while True:
        masukan = input("Masukkan nilai (0-100, -1 untuk berhenti): ")
        try:
            nilai = int(masukan)
        except ValueError:
            print("Nilai tidak valid, coba lagi.")
            continue

        if nilai == -1:
            break
        if nilai < 0 or nilai > 100:
            print("Nilai tidak valid, coba lagi.")
            continue

        # Nilai valid: hitung statistik dan kategorinya.
        jumlah_valid += 1
        total += nilai
        if tertinggi is None or nilai > tertinggi:
            tertinggi = nilai
        if terendah is None or nilai < terendah:
            terendah = nilai
        if nilai >= 60:
            jumlah_lulus += 1
        kategori[kategori_nilai(nilai)] += 1

    if jumlah_valid == 0:
        print("Belum ada data nilai yang dimasukkan.")
        return

    rata_rata = total / jumlah_valid
    print("--- Hasil Analisis ---")
    print(f"Jumlah nilai valid : {jumlah_valid}")
    print(f"Rata-rata          : {rata_rata}")
    print(f"Nilai tertinggi    : {tertinggi}")
    print(f"Nilai terendah     : {terendah}")
    print(f"Jumlah lulus       : {jumlah_lulus} siswa")
    print(f"Kategori A         : {kategori['A']}")
    print(f"Kategori B         : {kategori['B']}")
    print(f"Kategori C         : {kategori['C']}")
    print(f"Kategori D         : {kategori['D']}")


if __name__ == "__main__":
    main()
