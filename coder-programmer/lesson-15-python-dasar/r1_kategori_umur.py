"""Pelajaran 15 — Python Dasar: Variabel dan Kontrol Alur (Putaran 1).
Program meminta umur pengguna, mencetak kategori anak/remaja/dewasa
dengan if-elif-else, lalu memakai for untuk hitung mundur 5 ke 1.
Diuji dengan umur 10, 16, dan 25 (via argumen baris perintah agar
pengujian otomatis; tanpa argumen, program meminta input interaktif).
"""

import sys


def kategori_umur(umur: int) -> str:
    if umur < 13:
        return "anak"
    elif umur < 18:
        return "remaja"
    else:
        return "dewasa"


def main() -> None:
    if len(sys.argv) > 1:
        umur = int(sys.argv[1])
    else:
        umur = int(input("Berapa umur kamu? "))
    print(f"Umur {umur} tahun: kamu termasuk kategori {kategori_umur(umur)}.")
    print("Hitung mundur:")
    for i in range(5, 0, -1):
        print(i)
    print("Mulai!")


if __name__ == "__main__":
    main()
