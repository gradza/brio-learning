# L10 Putaran 2 (server) — Penentu Kelulusan dan Beasiswa
# Kuis baru: umur = input(...) bertipe str; umur + 5 -> TypeError (indeks 2).

def predikat(rata):
    if rata >= 90:
        return "Istimewa"
    elif rata >= 75:
        return "Baik"
    return "Perlu Perbaikan"


def proses(nama, usia, mat, bind, ipa, kehadiran, ekskul):
    rata = (mat + bind + ipa) / 3
    lulus = rata >= 75 and kehadiran >= 80
    beasiswa = rata >= 85 and (kehadiran >= 90 or ekskul) and usia <= 18
    return {
        "nama": nama, "usia": usia, "rata_rata": rata, "kehadiran": kehadiran,
        "lulus": lulus, "beasiswa": beasiswa, "predikat": predikat(rata),
    }


def cetak(r):
    print(f"Nama: {r['nama']} | Usia: {r['usia']} | Rata-rata: {r['rata_rata']:.2f} "
          f"| Kehadiran: {r['kehadiran']}% | Lulus: {r['lulus']} | Beasiswa: {r['beasiswa']} "
          f"| Predikat: {r['predikat']}")
    print(f"Tipe data rata_rata: {type(r['rata_rata']).__name__}, tipe data lulus: {type(r['lulus']).__name__}")


def main():
    nama = input("Nama lengkap: ")
    usia = int(input("Usia: "))
    mat = float(input("Nilai Matematika: "))
    bind = float(input("Nilai Bahasa Indonesia: "))
    ipa = float(input("Nilai IPA: "))
    kehadiran = float(input("Persentase kehadiran: "))
    jawab = input("Ikut ekstrakurikuler? (ya/tidak): ").strip().lower()
    ekskul = jawab == "ya"
    cetak(proses(nama, usia, mat, bind, ipa, kehadiran, ekskul))


if __name__ == "__main__":
    main()


def _tes():
    # Siswa 1: lulus DAN layak beasiswa (rata 90, hadir 95, ekskul, usia 17)
    r1 = proses("Alya", 17, 90.0, 88.0, 92.0, 95.0, True)
    assert abs(r1["rata_rata"] - 90.0) < 1e-9 and r1["lulus"] is True
    assert r1["beasiswa"] is True and r1["predikat"] == "Istimewa"
    # Siswa 2: tidak lulus (rata 60, hadir 70)
    r2 = proses("Budi", 19, 60.0, 62.0, 58.0, 70.0, False)
    assert r2["lulus"] is False and r2["beasiswa"] is False
    assert r2["predikat"] == "Perlu Perbaikan"
    # Kuis: input() menghasilkan str; str + int -> TypeError
    try:
        _ = "20" + 5
        raise AssertionError("seharusnya TypeError")
    except TypeError:
        pass
    print("TES L10 R2: Alya lulus+beasiswa+Istimewa; Budi tidak lulus; kuis TypeError — semua lulus.")
