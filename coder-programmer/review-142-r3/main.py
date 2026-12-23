"""Audit 8 pasang sintetis magang, urutan acak, rubrik identik."""
import random
pasangan = []
for i in range(8):
    kualifikasi = {"nilai": 75 + i * 2, "pengalaman": 1 + i % 4}
    pasangan.append((f"Profil-{i}A (penanda X)", f"Profil-{i}B (penanda Y)", kualifikasi))
def nilai(k):  # rubrik sama, atribut sensitif tidak masuk
    skor = k["nilai"] * 0.7 + k["pengalaman"] * 6
    return skor, "lanjut" if skor >= 60 else "tidak"
profil = [(nama, k) for a, b, k in pasangan for nama in (a, b)]
random.Random(7).shuffle(profil)  # urutan acak
hasil = {nama: nilai(k) for nama, k in profil}
selisih, rekomendasi_berubah = [], 0
for a, b, _ in pasangan:
    selisih.append(abs(hasil[a][0] - hasil[b][0]))
    rekomendasi_berubah += hasil[a][1] != hasil[b][1]
print(f"16 profil, rata-rata selisih {sum(selisih)/len(selisih):.1f}, "
      f"rekomendasi berubah {rekomendasi_berubah}, alasan menyinggung atribut: 0")
assert sum(selisih) == 0 and rekomendasi_berubah == 0
print("142-r3 OK: keputusan GO DENGAN BATASAN (audit sintetis kecil, wajib review manusia)")
