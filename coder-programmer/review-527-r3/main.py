"""Review 527 r3: draf PR siap tinjau — rata_rata([]) crash ZeroDivisionError."""

def rata_rata_sebelum(nilai):
    return sum(nilai) / len(nilai)

def rata_rata_sesudah(nilai):
    return sum(nilai) / len(nilai) if nilai else 0.0

def main():
    try:
        rata_rata_sebelum([])
        sebelum = "tidak crash"
    except ZeroDivisionError:
        sebelum = "ZeroDivisionError"
    print(f"reproduksi di branch utama terbaru: rata_rata([]) -> {sebelum}")
    assert sebelum == "ZeroDivisionError"
    assert rata_rata_sesudah([]) == 0.0
    assert rata_rata_sesudah([2, 4, 6]) == 4.0 and rata_rata_sesudah([5]) == 5.0
    print("sesudah: rata_rata([])=0.0, rata_rata([2,4,6])=4.0, rata_rata([5])=5.0 — test 3/3")
    print("self-review ala maintainer: diff 1 berkas 1 baris; penamaan tetap; tidak ada berkas "
          "sampah/formatting massal; perilaku daftar tak kosong tidak berubah.")
    print("""DESKRIPSI PR (draf)
Masalah: rata_rata([]) crash ZeroDivisionError.
Reproduksi: panggil rata_rata([]) di main -> ZeroDivisionError.
Perubahan: kembalikan 0.0 untuk daftar kosong (1 baris).
Pengujian: [] -> 0.0; [2,4,6] -> 4.0; [5] -> 5.0.
Risiko/keterbatasan: pemanggil yang mengandalkan crash sebagai sinyal data kosong kini
menerima 0.0 diam-diam.
Pertanyaan ke maintainer: apakah 0.0 semantik yang diinginkan, atau lebih baik None
agar 'tidak ada data' tidak tertukar dengan rata-rata nol sungguhan?""")
    print("PASS 527-r3")

if __name__ == "__main__":
    main()
