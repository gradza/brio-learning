"""Prompt engineering: zero-shot vs few-shot disimulasikan aturan (lesson 605).

Substitusi jujur: tidak ada LLM yang dipanggil. Dua prompt tersimpan sebagai
berkas (prompt-zero-shot.txt, prompt-few-shot.txt). Pengklasifikasi aturan
sederhana mensimulasikan perilaku keduanya:
- zero-shot: hanya kata kunci umum (bagus/jelek) -> kaku pada kata tak dikenal.
- few-shot: "belajar" dari 3 contoh di prompt -> kosakata contoh (puas, cepat,
  kecewa, biasa saja, sesuai harga) ikut dikenali, meniru generalisasi contoh.
Set uji 5 ulasan dirancang jujur dan angka nyata dilaporkan apa adanya.
"""
from pathlib import Path

FOLDER = Path(__file__).parent

# Kosakata dasar yang "sudah diketahui model" tanpa contoh.
POSITIF_DASAR = {"bagus", "baik", "mantap", "suka"}
NEGATIF_DASAR = {"jelek", "buruk", "rusak", "benci"}

# Kosakata yang hanya muncul dari 3 contoh few-shot.
POSITIF_CONTOH = {"puas", "cepat"}
NEGATIF_CONTOH = {"kecewa", "lambat"}
NETRAL_CONTOH = {"biasa saja", "sesuai harga", "tidak istimewa"}


def klasifikasi(ulasan: str, few_shot: bool) -> str:
    teks = ulasan.lower()
    if few_shot and any(frasa in teks for frasa in NETRAL_CONTOH):
        return "NETRAL"
    pos = POSITIF_DASAR | (POSITIF_CONTOH if few_shot else set())
    neg = NEGATIF_DASAR | (NEGATIF_CONTOH if few_shot else set())
    skor = sum(k in teks for k in pos) - sum(k in teks for k in neg)
    if skor > 0:
        return "POSITIF"
    if skor < 0:
        return "NEGATIF"
    return "NETRAL"


SET_UJI = [
    ("Produknya bagus dan kemasan rapi.", "POSITIF"),
    ("Sangat puas, pengiriman cepat sekali!", "POSITIF"),
    ("Baru seminggu sudah rusak, jelek.", "NEGATIF"),
    ("Kecewa, barang datang lambat dan penyok.", "NEGATIF"),
    ("Biasa saja, sesuai harga.", "NETRAL"),
]


def main() -> None:
    # Prompt benar-benar ada sebagai berkas dan few-shot memuat 3 contoh.
    zero = (FOLDER / "prompt-zero-shot.txt").read_text(encoding="utf-8")
    few = (FOLDER / "prompt-few-shot.txt").read_text(encoding="utf-8")
    assert zero.count("Label:") == 1 and "{ulasan}" in zero
    assert few.count("Label: POSITIF") == 1
    assert few.count("Label: NEGATIF") == 1
    assert few.count("Label: NETRAL") == 1

    hasil = {}
    for nama, few_shot in [("zero-shot", False), ("few-shot", True)]:
        benar = 0
        for ulasan, label in SET_UJI:
            tebakan = klasifikasi(ulasan, few_shot)
            benar += tebakan == label
            print(f"  [{nama}] {tebakan:8s} (seharusnya {label:8s}) {ulasan}")
        hasil[nama] = benar

    assert hasil["few-shot"] >= hasil["zero-shot"], hasil
    print(f"PASS lesson-605: zero-shot {hasil['zero-shot']}/5 benar, "
          f"few-shot {hasil['few-shot']}/5 benar pada set uji buatan")


if __name__ == "__main__":
    main()
