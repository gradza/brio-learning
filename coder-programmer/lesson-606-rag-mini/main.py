"""RAG mini: chunking + pencarian kata kunci TF sederhana (lesson 606).

Substitusi jujur: tanpa embedding/LLM. Retrieval memakai skor TF kata kunci
yang tumpang tindih antara pertanyaan dan chunk — cukup untuk menunjukkan
alur chunk -> retrieve -> jawab-dari-chunk, termasuk kegagalannya.
"""
import re
from collections import Counter

PARAGRAF = [
    "BFS menelusuri graph lapis demi lapis memakai queue, sehingga cocok "
    "untuk mencari jalur terpendek pada graph tanpa bobot.",
    "Memoization menyimpan hasil submasalah yang berulang agar rekursi "
    "tidak menghitung ulang; syaratnya submasalah yang sama muncul berkali-kali.",
    "Rilis bertahap ke lima persen pengguna membatasi dampak masalah serius; "
    "rollout dapat dihentikan sebelum menjangkau semua pengguna.",
    "Alert yang baik berbasis gejala yang dirasakan pengguna, misalnya "
    "error-rate di atas ambang selama beberapa menit, bukan lonjakan CPU sesaat.",
    "Kunci penandatanganan aplikasi harus dicadangkan di dua lokasi terpisah; "
    "kehilangannya dapat mengunci pengembang dari memperbarui aplikasinya.",
]

STOPWORD = {"apa", "yang", "dan", "di", "ke", "dari", "untuk", "pada",
            "adalah", "itu", "ini", "dengan", "agar", "dapat", "berapa"}


def token(teks: str) -> list[str]:
    return [k for k in re.findall(r"[a-z0-9%]+", teks.lower())
            if k not in STOPWORD]


def chunking(paragraf: list[str], maks_kata: int = 18) -> list[str]:
    """Pecah paragraf panjang menjadi chunk <= maks_kata kata."""
    chunks = []
    for p in paragraf:
        kata = p.split()
        for i in range(0, len(kata), maks_kata):
            chunks.append(" ".join(kata[i:i + maks_kata]))
    return chunks


def cari(pertanyaan: str, chunks: list[str]) -> tuple[int, int]:
    """Skor TF: jumlah kemunculan kata pertanyaan di chunk. (indeks, skor)"""
    kata_q = Counter(token(pertanyaan))
    terbaik, skor_terbaik = -1, 0
    for i, chunk in enumerate(chunks):
        tf = Counter(token(chunk))
        skor = sum(tf[k] * n for k, n in kata_q.items())
        if skor > skor_terbaik:
            terbaik, skor_terbaik = i, skor
    return terbaik, skor_terbaik


def main() -> None:
    chunks = chunking(PARAGRAF)
    assert len(chunks) >= len(PARAGRAF)
    for i, c in enumerate(chunks):
        print(f"  chunk[{i}]: {c[:70]}...")

    uji = [
        # (pertanyaan, potongan teks chunk yang benar)
        ("Struktur apa yang membuat BFS lapis demi lapis memakai queue?", "queue"),
        ("Mengapa rilis bertahap lima persen pengguna lebih aman?", "lima persen"),
        # Pertanyaan gagal yang dirancang jujur: sinonim murni.
        ("Bagaimana cara mencadangkan kredensial penandatangan agar tidak hilang?",
         "Kunci penandatanganan"),
    ]
    benar = 0
    for pertanyaan, penanda in uji:
        idx, skor = cari(pertanyaan, chunks)
        ketemu = idx >= 0 and penanda in chunks[idx]
        benar += ketemu
        print(f"  Q: {pertanyaan}\n     -> chunk[{idx}] skor={skor} "
              f"{'BENAR' if ketemu else 'GAGAL'}")

    # Dua pertanyaan kata-kunci langsung harus ketemu; yang sinonim gagal
    # karena TF tidak tahu 'kredensial' ~ 'kunci' — di sinilah embedding
    # (vektor makna) menolong di RAG sungguhan.
    assert benar == 2, f"diharapkan 2/3 ketemu, dapat {benar}"
    print(f"PASS lesson-606: {len(PARAGRAF)} paragraf -> {len(chunks)} chunk, "
          f"retrieval TF benar {benar}/3 (1 gagal: sinonim tanpa kata bersama)")


if __name__ == "__main__":
    main()
