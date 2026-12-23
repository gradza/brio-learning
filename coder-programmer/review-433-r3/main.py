# Review 433 r3 - Tiga strategi greedy jadwal vs brute force.
# Kesimpulan (5 kalimat):
# 1) Strategi selesai-awal tidak menemukan penyangkal pada 300 kasus acak ini,
#    sedangkan mulai-awal dan durasi-terpendek masing-masing punya penyangkal.
# 2) Selesai-awal unggul karena ia menyisakan ruang waktu terbesar bagi kegiatan
#    berikutnya: kegiatan yang berakhir paling cepat tidak pernah merugikan,
#    sebab kegiatan optimal pertama mana pun dapat diganti dengannya tanpa
#    mengurangi jumlah kegiatan yang muat sesudahnya.
# 3) Mulai-awal gagal karena kegiatan yang mulai duluan bisa berlangsung lama
#    dan menghalangi dua kegiatan pendek sesudahnya.
# 4) Durasi-terpendek gagal karena kegiatan sangat pendek di tengah jadwal
#    dapat memotong ruang sehingga kegiatan di kiri dan kanannya tidak muat.
# 5) Tiga ratus kasus tanpa penyangkal bukan bukti matematis; itu hanya bukti
#    empiris, sedangkan kepastian selesai-awal datang dari argumen pertukaran
#    (exchange argument) pada kalimat kedua.
import itertools
import random

DATA = [("A", 0, 6), ("B", 1, 4), ("C", 4, 7),
        ("D", 6, 9), ("E", 8, 11), ("F", 3, 5)]

# Kunci urutan; seri dipecah selesai-awal lalu nama.
STRATEGI = {
    "mulai-awal": lambda a: (a[1], a[2], a[0]),
    "durasi-terpendek": lambda a: (a[2] - a[1], a[2], a[0]),
    "selesai-awal": lambda a: (a[2], a[0]),
}


def greedy(kegiatan, kunci):
    terpilih, akhir_terakhir = [], float("-inf")
    for nama, mulai, selesai in sorted(kegiatan, key=kunci):
        if mulai >= akhir_terakhir:
            terpilih.append((nama, mulai, selesai))
            akhir_terakhir = selesai
    return terpilih


def cocok(subset):
    urut = sorted(subset, key=lambda a: (a[1], a[2], a[0]))
    return all(urut[i][1] >= urut[i - 1][2] for i in range(1, len(urut)))


def brute_force(kegiatan):
    terbaik = []
    for r in range(len(kegiatan) + 1):
        for subset in itertools.combinations(kegiatan, r):
            if cocok(subset) and (
                len(subset) > len(terbaik)
                or (len(subset) == len(terbaik)
                    and tuple(a[0] for a in subset) < tuple(a[0] for a in terbaik))
            ):
                terbaik = list(subset)
    return sorted(terbaik, key=lambda a: (a[1], a[2], a[0]))


def sederhanakan(kegiatan, kunci):
    # Hapus kegiatan satu per satu selama strategi tetap gagal.
    kegiatan = list(kegiatan)
    berubah = True
    while berubah:
        berubah = False
        for a in list(kegiatan):
            sisa = [x for x in kegiatan if x != a]
            if sisa and len(greedy(sisa, kunci)) < len(brute_force(sisa)):
                kegiatan, berubah = sisa, True
    return kegiatan


def nama(daftar):
    return ",".join(a[0] for a in daftar) or "-"


print("== Data soal A(0,6) B(1,4) C(4,7) D(6,9) E(8,11) F(3,5) ==")
optimal_data = brute_force(DATA)
for label, kunci in STRATEGI.items():
    hasil = greedy(DATA, kunci)
    print(f"{label:18s}: {nama(hasil)} ({len(hasil)} kegiatan)")
print(f"{'brute force':18s}: {nama(optimal_data)} ({len(optimal_data)} kegiatan)")

# 300 kasus acak seed 42: 9 kegiatan, mulai 0-14, durasi 1-6.
rng = random.Random(42)
gagal = {label: 0 for label in STRATEGI}
penyangkal_pertama = {}
for kasus in range(300):
    kegiatan = []
    for i in range(9):
        mulai = rng.randint(0, 14)
        kegiatan.append((chr(ord("A") + i), mulai, mulai + rng.randint(1, 6)))
    optimum = len(brute_force(kegiatan))
    for label, kunci in STRATEGI.items():
        if len(greedy(kegiatan, kunci)) < optimum:
            gagal[label] += 1
            penyangkal_pertama.setdefault(label, (kasus, kegiatan))

print("\n== 300 kasus acak (seed 42, 9 kegiatan/kasus) ==")
for label in STRATEGI:
    print(f"{label:18s}: gagal {gagal[label]}/300 kasus")
assert gagal["selesai-awal"] == 0, "selesai-awal harus selalu = brute force"

print("\n== Contoh penyangkal pertama, disederhanakan ==")
for label, kunci in STRATEGI.items():
    if label not in penyangkal_pertama:
        print(f"{label}: tidak ada penyangkal dalam 300 kasus")
        continue
    kasus, kegiatan = penyangkal_pertama[label]
    kecil = sederhanakan(kegiatan, kunci)
    g, o = greedy(kecil, kunci), brute_force(kecil)
    terlewat = [a for a in o if a not in g]
    # Penghalang: pilihan greedy yang tumpang-tindih dengan kegiatan optimal
    # yang terlewat, atau yang dipilih lebih dulu sehingga urutan greedy
    # melewatkannya (kasus durasi-terpendek).
    penghalang = [a for a in g
                  if any(a[1] < t[2] and t[1] < a[2] for t in terlewat)] or g
    print(f"{label} (kasus #{kasus}, disederhanakan jadi {len(kecil)} kegiatan):")
    print("  kegiatan :", " ".join(f"{n}({s},{e})" for n, s, e in kecil))
    print(f"  greedy   : {nama(g)} ({len(g)})")
    print(f"  optimal  : {nama(o)} ({len(o)})")
    print("  penghalang (pilihan greedy penyebab optimal terlewat):",
          " ".join(f"{n}({s},{e})" for n, s, e in penghalang),
          "| terlewat:", " ".join(f"{n}({s},{e})" for n, s, e in terlewat))
    assert len(g) < len(o) and penghalang and terlewat

print("\nSEMUA ASSERT LULUS: selesai-awal = brute force di 300/300 kasus.")
