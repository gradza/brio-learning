"""L72 Ronde 1 — Statistik (latihan Space): 30 waktu muat + outlier 15 detik."""
import statistics
# 30 waktu muat halaman (detik), realistis 0.8-2.5 dtk
waktu = [1.2, 0.9, 1.5, 1.1, 2.0, 1.3, 0.8, 1.7, 1.4, 1.0,
         1.6, 1.2, 0.9, 2.2, 1.1, 1.8, 1.3, 1.0, 1.5, 1.4,
         2.4, 0.9, 1.2, 1.6, 1.1, 1.9, 1.3, 1.5, 1.0, 1.7]
assert len(waktu) == 30
def ringkas(data, label):
    m = statistics.mean(data); med = statistics.median(data); sd = statistics.stdev(data)
    print(f"{label}: n={len(data)} mean={m:.3f} median={med:.3f} std={sd:.3f} min={min(data)} max={max(data)}")
    return m, med, sd
m1, med1, sd1 = ringkas(waktu, "Sebelum outlier")
dengan_outlier = waktu + [15.0]
m2, med2, sd2 = ringkas(dengan_outlier, "Sesudah outlier 15 dtk")
print(f"\nPerubahan: mean {m1:.3f} -> {m2:.3f} (+{m2-m1:.3f}), median {med1:.3f} -> {med2:.3f} (+{med2-med1:.3f}), std {sd1:.3f} -> {sd2:.3f}")
# verifikasi: median nyaris tak bergerak, mean & std melonjak
assert abs(med2 - med1) <= 0.1 and (m2 - m1) > 0.4 and sd2 > 3 * sd1
print("""
KESIMPULAN (4 kalimat):
1. Satu outlier 15 detik menaikkan rata-rata (mean) dari ~1.4 detik menjadi ~1.85 detik, sehingga mean tidak lagi mewakili pengalaman pengguna biasa.
2. Median hampir tidak berubah (tetap ~1.3 detik) karena median hanya melihat nilai tengah dan kebal terhadap satu nilai ekstrem.
3. Standar deviasi melonjak lebih dari 3x lipat, menandakan penyebaran data tampak jauh lebih besar padahal 30 dari 31 pengukuran tetap normal.
4. Untuk laporan performa halaman, median (atau persentil p95) lebih tepat daripada mean bila ada outlier, dan outlier 15 detik harus diselidiki terpisah (mis. timeout jaringan) bukan dicampur ke rata-rata.
""")
print("PASS Ronde 1: mean/median/std sebelum & sesudah outlier terhitung dan terverifikasi.")
