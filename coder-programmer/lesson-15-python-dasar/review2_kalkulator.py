# L15 Putaran 2 — Kalkulator Nilai Akhir
# Kuis baru: total = 0; for i in range(1,5): total += i  -> 1+2+3+4 = 10 (indeks 1).

def predikat(rata):
    if rata >= 90:
        return "A - Sangat Baik"
    elif rata >= 75:
        return "B - Baik"
    elif rata >= 60:
        return "C - Cukup"
    return "D - Perlu Perbaikan"


def hitung(jumlah, nilai_list):
    """Versi yang bisa diuji: nilai_list sudah tervalidasi (0-100)."""
    total = sum(nilai_list)
    rata = total / jumlah
    return total, rata, predikat(rata), ("Lulus" if rata >= 60 else "Remedial")


def main():
    jumlah = int(input("Jumlah mata pelajaran: "))
    total = 0
    for i in range(1, jumlah + 1):
        while True:
            nilai = int(input(f"Nilai mata pelajaran ke-{i} (0-100): "))
            if 0 <= nilai <= 100:
                break
            print("Nilai tidak valid (harus 0-100), masukkan ulang.")
        total += nilai
    rata = total / jumlah
    print(f"Total: {total}")
    print(f"Rata-rata: {rata:.2f}")
    print(f"Predikat: {predikat(rata)}")
    print(f"Status: {'Lulus' if rata >= 60 else 'Remedial'}")


if __name__ == "__main__":
    main()


# --- Tes otomatis (dijalankan saat file diimpor/dites) ---
def _tes():
    # Kasus 1: 90, 85, 80 -> total 255, rata 85.0, B - Baik, Lulus
    assert hitung(3, [90, 85, 80]) == (255, 85.0, "B - Baik", "Lulus")
    # Kasus 2: 50, 55 -> total 105, rata 52.5, D - Perlu Perbaikan, Remedial
    assert hitung(2, [50, 55]) == (105, 52.5, "D - Perlu Perbaikan", "Remedial")
    # Kasus 3 (validasi): nilai 120 ditolak, lalu 70 diterima — logika while di main;
    # di sini buktikan predikat batas: 90 -> A, 75 -> B, 60 -> C, 59.9 -> D
    assert predikat(90) == "A - Sangat Baik"
    assert predikat(75) == "B - Baik"
    assert predikat(60) == "C - Cukup"
    assert predikat(59.9) == "D - Perlu Perbaikan"
    # Kuis: 1+2+3+4 = 10
    total = 0
    for i in range(1, 5):
        total = total + i
    assert total == 10
    print("TES L15 R2: semua kasus lulus (255/85.0/B/Lulus; 105/52.5/D/Remedial; batas predikat; kuis total=10).")
