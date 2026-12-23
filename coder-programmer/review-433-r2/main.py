# 433 - Greedy jadwal aktivitas (review ronde 2)
# Penjelasan: Greedy selesai tercepat optimal untuk memaksimalkan JUMLAH aktivitas
# karena aktivitas yang selesai paling awal menyisakan ruang terbanyak untuk sisanya,
# dan argumen tukar (exchange argument) menunjukkan pilihan pertama ini tidak pernah
# merugikan solusi optimal mana pun. Sebaliknya, mulai tercepat bisa memilih satu
# aktivitas sangat panjang yang memblokir banyak aktivitas pendek. Durasi terpendek
# juga bisa gagal karena aktivitas pendek di tengah jadwal dapat memblokir dua
# aktivitas lain sekaligus. Namun greedy selesai tercepat hanya mengoptimalkan jumlah,
# bukan nilai total, sehingga ia gagal bila aktivitas bernilai sangat berbeda.
from itertools import combinations
from collections import namedtuple

Aktivitas = namedtuple("Aktivitas", "nama mulai selesai nilai", defaults=[1])

def pilihAktivitas(aktivitas, kunci):
    # Greedy generik: urutkan menurut kunci, ambil bila tidak bentrok dengan yang terakhir diambil.
    terpilih, selesai_terakhir = [], float("-inf")
    for a in sorted(aktivitas, key=kunci):
        if a.mulai >= selesai_terakhir:
            terpilih.append(a)
            selesai_terakhir = a.selesai
    return terpilih

def maksimum_bruteforce(aktivitas):
    # Verifikasi maksimum sebenarnya dengan mencoba semua subset (n kecil).
    terbaik = 0
    for r in range(len(aktivitas) + 1):
        for subset in combinations(aktivitas, r):
            urut = sorted(subset, key=lambda a: a.mulai)
            if all(urut[i].selesai <= urut[i + 1].mulai for i in range(len(urut) - 1)):
                terbaik = max(terbaik, r)
    return terbaik

VARIAN = {
    "selesai tercepat": lambda a: (a.selesai, a.mulai),
    "mulai tercepat": lambda a: (a.mulai, a.selesai),
    "durasi terpendek": lambda a: (a.selesai - a.mulai, a.selesai),
}

SKENARIO = {
    "Skenario 1": [Aktivitas("A", 0, 10), Aktivitas("B", 1, 2),
                   Aktivitas("C", 2, 3), Aktivitas("D", 3, 4)],
    "Skenario 2": [Aktivitas("E", 0, 3), Aktivitas("F", 2, 4), Aktivitas("G", 3, 6)],
}

hasil = {}
print(f"{'Skenario':<12} {'Varian':<18} {'Terpilih':<12} {'Jumlah':<7} {'Maks':<5} Status")
for nama_skenario, aktivitas in SKENARIO.items():
    maks = maksimum_bruteforce(aktivitas)
    for nama_varian, kunci in VARIAN.items():
        terpilih = pilihAktivitas(aktivitas, kunci)
        nama = [a.nama for a in terpilih]
        hasil[(nama_skenario, nama_varian)] = nama
        status = "maksimum" if len(nama) == maks else "GAGAL MAKSIMUM"
        print(f"{nama_skenario:<12} {nama_varian:<18} {','.join(nama):<12} "
              f"{len(nama):<7} {maks:<5} {status}")

# Assert hasil persis per skenario/varian.
assert hasil[("Skenario 1", "selesai tercepat")] == ["B", "C", "D"]
assert hasil[("Skenario 1", "mulai tercepat")] == ["A"]          # gagal: A panjang memblokir B,C,D
assert hasil[("Skenario 1", "durasi terpendek")] == ["B", "C", "D"]
assert hasil[("Skenario 2", "selesai tercepat")] == ["E", "G"]
assert hasil[("Skenario 2", "mulai tercepat")] == ["E", "G"]
assert hasil[("Skenario 2", "durasi terpendek")] == ["F"]        # gagal: F pendek di tengah memblokir E & G
assert maksimum_bruteforce(SKENARIO["Skenario 1"]) == 3
assert maksimum_bruteforce(SKENARIO["Skenario 2"]) == 2

# Contoh <= 4 aktivitas bernilai beda: greedy selesai tercepat gagal memaksimalkan NILAI.
bernilai = [Aktivitas("P", 0, 2, 1), Aktivitas("Q", 2, 4, 1), Aktivitas("R", 0, 4, 100)]
greedy = pilihAktivitas(bernilai, VARIAN["selesai tercepat"])
nilai_greedy = sum(a.nilai for a in greedy)
nilai_optimal = max(
    sum(a.nilai for a in subset)
    for r in range(len(bernilai) + 1)
    for subset in combinations(bernilai, r)
    if all(x.selesai <= y.mulai for x, y in zip(sorted(subset, key=lambda a: a.mulai),
                                                sorted(subset, key=lambda a: a.mulai)[1:]))
)
print(f"\nContoh nilai: greedy selesai tercepat memilih {[a.nama for a in greedy]} "
      f"nilai total {nilai_greedy}, padahal optimal R saja bernilai {nilai_optimal}.")
assert [a.nama for a in greedy] == ["P", "Q"]
assert nilai_greedy == 2 and nilai_optimal == 100 and nilai_greedy < nilai_optimal
print("433 OK: semua assert lulus.")
