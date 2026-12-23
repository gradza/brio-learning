# 456 Statistik Dasar (review ronde 2): audit klaim kenaikan rata-rata sesi.
data = {  # minggu: {segmen: (pengguna, mean, median, p90)}
 1: {"Gratis": (800, 10, 9, 18), "Premium": (200, 50, 46, 78)},
 2: {"Gratis": (500, 9, 8, 16), "Premium": (500, 45, 42, 70)},
}
def mean_tertimbang(minggu, bobot=None):
    total = sum(v[0] for v in data[minggu].values())
    if bobot is None:
        return sum(v[0] * v[1] for v in data[minggu].values()) / total
    return sum(bobot[s] * data[minggu][s][1] for s in data[minggu])

m1, m2 = mean_tertimbang(1), mean_tertimbang(2)
print(f"mean gabungan minggu1={m1:.1f} minggu2={m2:.1f} (klaim 18->27: {'benar hitung' if (m1,m2)==(18,27) else 'salah'})")
assert (m1, m2) == (18.0, 27.0)
for seg in ("Gratis", "Premium"):
    a, b = data[1][seg], data[2][seg]
    print(f"{seg}: mean {a[1]}->{b[1]} ({(b[1]/a[1]-1)*100:+.0f}%), "
          f"median {a[2]}->{b[2]} ({(b[2]/a[2]-1)*100:+.0f}%), "
          f"p90 {a[3]}->{b[3]} ({(b[3]/a[3]-1)*100:+.0f}%)")
    assert b[1] < a[1] and b[2] < a[2] and b[3] < a[3]  # semua segmen turun
prop1 = data[1]["Premium"][0] / 1000; prop2 = data[2]["Premium"][0] / 1000
print(f"proporsi Premium {prop1:.0%} -> {prop2:.0%}")
standar = mean_tertimbang(2, {"Gratis": 0.8, "Premium": 0.2})
print(f"mean minggu2 terstandardisasi komposisi minggu1 = {standar:.1f} (vs 18,0 minggu1)")
assert standar == 16.2 and standar < m1

laporan = """Mean gabungan memang naik dari 18 menjadi 27 menit, tetapi kenaikan itu
bukan bukti pengguna berperilaku lebih lama. Di segmen Gratis mean turun dari
10 ke 9 menit, median 9 ke 8, p90 18 ke 16. Di segmen Premium mean turun 50 ke
45, median 46 ke 42, p90 78 ke 70. Yang berubah besar adalah komposisi:
pengguna Premium naik dari 20 persen menjadi 50 persen populasi, dan segmen itu
secara alami berdurasi jauh lebih lama. Ini contoh paradoks Simpson: agregat
bergerak berlawanan dengan setiap kelompoknya. Bila komposisi minggu kedua
distandardisasi ke bobot minggu pertama, mean-nya 16,2 menit, justru di bawah
18 menit, jadi setelah komposisi dikendalikan durasi menurun. Median gabungan
juga tidak boleh dihitung dengan merata-ratakan median segmen, karena median
adalah nilai tengah distribusi gabungan dan bergantung pada seluruh sebaran
serta jumlah tiap segmen, bukan rata-rata dua nilai tengah. Dashboard pengganti
harus menampilkan per segmen: jumlah pengguna dan proporsinya, mean, median,
p90, serta mean terstandardisasi komposisi tetap. Sebelum menyimpulkan fitur
menyebabkan perubahan, perlu pemeriksaan tambahan seperti eksperimen A/B atau
kohort pengguna yang sama antar-minggu, agar perubahan komposisi, musiman, dan
kampanye akuisisi tidak disalahartikan sebagai efek fitur."""
kata = len(laporan.split())
print(laporan); print(f"({kata} kata)")
assert 150 <= kata <= 200
print("Kesimpulan tegas: klaim keberhasilan fitur TIDAK didukung data.")
print("456 r2 PASS: mean tertimbang terverifikasi, Simpson terstandardisasi 16,2 < 18")
