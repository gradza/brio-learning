"""L17 Ronde 1 — Percabangan dan Perulangan.
Program meminta 5 nilai siswa, lalu dengan for dan if mencetak tiap nilai
beserta statusnya (Lulus jika >= 60, Remedial jika < 60), kemudian mencetak
rata-rata dan jumlah siswa yang lulus.

Jalankan:  python3 r1_nilai.py
           (ketik 5 nilai, satu per baris)
Uji cepat: printf '40\n60\n75\n90\n100\n' | python3 r1_nilai.py
"""

AMBANG_LULUS = 60
JUMLAH_SISWA = 5


def status_nilai(nilai: float) -> str:
    """Percabangan: tentukan status dari satu nilai."""
    if nilai >= AMBANG_LULUS:
        return "Lulus"
    else:
        return "Remedial"


def main() -> None:
    nilai_list = []

    # Perulangan for: jumlah pengulangan sudah diketahui (5 siswa).
    for i in range(1, JUMLAH_SISWA + 1):
        nilai = float(input(f"Masukkan nilai siswa ke-{i}: "))
        nilai_list.append(nilai)
        print(f"Nilai {nilai:g}: {status_nilai(nilai)}")

    rata_rata = sum(nilai_list) / len(nilai_list)
    jumlah_lulus = sum(1 for n in nilai_list if n >= AMBANG_LULUS)

    print(f"Rata-rata: {rata_rata:.1f}")
    print(f"Jumlah siswa yang lulus: {jumlah_lulus} dari {JUMLAH_SISWA}")


if __name__ == "__main__":
    main()
