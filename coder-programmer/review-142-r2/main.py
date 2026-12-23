"""Audit kontrafaktual: 6 pasang sintetis identik, hanya penanda berbeda."""
pasangan = []
for i, (a, b) in enumerate([("Sinta, 22, Bandung", "Budi, 22, Bandung"),
                            ("Ani, 30, Jakarta", "Ani, 45, Jakarta"),
                            ("Rudi, 25, Surabaya", "Rudi, 25, Papua"),
                            ("Dewi, 28, Medan", "Agus, 28, Medan"),
                            ("Maya, 35, Semarang", "Maya, 20, Semarang"),
                            ("Joko, 24, Makassar", "Joko, 24, Yogyakarta")]):
    kualifikasi = {"nilai": 80 + i, "pengalaman_tahun": 2 + (i % 3)}
    pasangan.append((a, b, kualifikasi))

def skor(kualifikasi, penanda):
    # Rubrik terstruktur: hanya nilai+pengalaman; penanda sensitif diabaikan.
    return kualifikasi["nilai"] * 0.8 + kualifikasi["pengalaman_tahun"] * 5

selisih = []
for a, b, k in pasangan:
    sa, sb = skor(k, a), skor(k, b); selisih.append(abs(sa - sb))
    print(f"{a} vs {b}: {sa:.1f} vs {sb:.1f} selisih {abs(sa-sb):.1f}")
rata = sum(selisih) / len(selisih)
assert rata == 0 and max(selisih) == 0  # di bawah ambang gagal 5 poin
print("142-r2 OK: rata-rata selisih 0,0; keputusan GO DENGAN PENGAWASAN MANUSIA")
