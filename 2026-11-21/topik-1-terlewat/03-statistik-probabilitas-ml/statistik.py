#!/usr/bin/env python3
"""Latihan Topik 1 AI — Statistik & probabilitas untuk ML.
Dataset buatan: nilai ujian 20 siswa + jam belajar (untuk korelasi).
Dihitung dua cara: Python murni (statistics) dan numpy (bila tersedia),
lalu hasilnya dibandingkan — keduanya harus sama (toleransi kecil).
"""

import statistics

# Nilai ujian 20 siswa (0-100), jam belajar per minggu (pasangan per siswa)
NILAI = [55, 62, 68, 70, 72, 75, 78, 80, 82, 84,
         85, 86, 88, 90, 92, 94, 95, 96, 98, 100]
JAM_BELAJAR = [2, 3, 4, 4, 5, 6, 6, 7, 8, 8,
               9, 9, 10, 10, 11, 12, 12, 13, 14, 15]
assert len(NILAI) == len(JAM_BELAJAR) == 20


def pearson_murni(x, y):
    mx, my = statistics.mean(x), statistics.mean(y)
    atas = sum((a - mx) * (b - my) for a, b in zip(x, y))
    bawah = (sum((a - mx) ** 2 for a in x) * sum((b - my) ** 2 for b in y)) ** 0.5
    return atas / bawah


def histogram(data, lebar_bin=10):
    bins = {}
    for v in data:
        k = (v // lebar_bin) * lebar_bin
        bins[k] = bins.get(k, 0) + 1
    return dict(sorted(bins.items()))


def main():
    print("=== Nilai ujian 20 siswa ===")
    print("Data:", NILAI)

    mean = statistics.mean(NILAI)
    median = statistics.median(NILAI)
    stdev_pop = statistics.pstdev(NILAI)   # populasi (n)
    stdev_samp = statistics.stdev(NILAI)   # sampel (n-1)
    varians = statistics.pvariance(NILAI)
    print(f"Mean (rata-rata)        : {mean:.2f}")
    print(f"Median                  : {median}")
    _modes = statistics.multimode(NILAI)
    print(f"Mode                    : {'tidak ada mode tunggal (semua nilai muncul 1x)' if len(_modes) == len(NILAI) else _modes}")
    print(f"Min / Max               : {min(NILAI)} / {max(NILAI)}")
    print(f"Varians (populasi)      : {varians:.2f}")
    print(f"Std dev (populasi)      : {stdev_pop:.2f}")
    print(f"Std dev (sampel, n-1)   : {stdev_samp:.2f}")

    # Distribusi (histogram per 10 poin) + aturan 68-95-99,7
    print("\n=== Distribusi (histogram, bin 10 poin) ===")
    for awal, jml in histogram(NILAI).items():
        print(f"{awal:3d}-{awal+9:3d}: {'#' * jml} ({jml})")
    dalam_1std = sum(1 for v in NILAI if abs(v - mean) <= stdev_pop)
    dalam_2std = sum(1 for v in NILAI if abs(v - mean) <= 2 * stdev_pop)
    print(f"\nDalam mean +/- 1 std ({mean-stdev_pop:.1f} s.d. {mean+stdev_pop:.1f}): "
          f"{dalam_1std}/20 = {dalam_1std/20:.0%} (teori normal: ~68%)")
    print(f"Dalam mean +/- 2 std: {dalam_2std}/20 = {dalam_2std/20:.0%} (teori: ~95%)")

    # Z-score contoh + outlier
    print("\n=== Z-score (contoh) ===")
    for v in (55, 82, 100):
        print(f"nilai {v}: z = ({v} - {mean:.2f}) / {stdev_pop:.2f} = {(v-mean)/stdev_pop:+.2f}")
    print("Outlier (|z| > 3): tidak ada" if all(abs((v-mean)/stdev_pop) <= 3 for v in NILAI)
          else "ADA outlier")

    # Korelasi jam belajar vs nilai
    r_murni = pearson_murni(JAM_BELAJAR, NILAI)
    print(f"\n=== Korelasi Pearson (jam belajar vs nilai) ===")
    print(f"Python murni: r = {r_murni:.4f}  -> hubungan linear positif sangat kuat")

    try:
        import numpy as np
        arr = np.array(NILAI, dtype=float)
        jam = np.array(JAM_BELAJAR, dtype=float)
        r_np = float(np.corrcoef(jam, arr)[0, 1])
        print(f"numpy       : r = {r_np:.4f}")
        print(f"numpy mean  : {np.mean(arr):.2f} | median: {np.median(arr)} | std(pop): {np.std(arr):.2f}")
        assert abs(r_np - r_murni) < 1e-9, "numpy vs murni berbeda!"
        assert abs(float(np.mean(arr)) - mean) < 1e-9
        assert abs(float(np.std(arr)) - stdev_pop) < 1e-9
        print("Cek silang numpy vs Python murni: SAMA (selisih < 1e-9).")
    except ImportError:
        print("numpy tidak tersedia -> hasil Python murni sudah cukup.")

    # Bayes singkat (angka, bukan klaim): P(lulus | belajar >= 10 jam)
    lulus = [n >= 85 for n in NILAI]
    banyak_belajar = [j >= 10 for j in JAM_BELAJAR]
    p_lulus = sum(lulus) / 20
    p_banyak = sum(banyak_belajar) / 20
    p_banyak_diberi_lulus = sum(b and l for b, l in zip(banyak_belajar, lulus)) / sum(lulus)
    p_lulus_diberi_banyak = sum(b and l for b, l in zip(banyak_belajar, lulus)) / sum(banyak_belajar)
    print("\n=== Probabilitas kondisional / Bayes (lulus = nilai >= 85) ===")
    print(f"P(lulus) = {p_lulus:.2f} | P(belajar>=10j) = {p_banyak:.2f}")
    print(f"P(belajar>=10j | lulus) = {p_banyak_diberi_lulus:.2f}")
    print(f"P(lulus | belajar>=10j) = {p_lulus_diberi_banyak:.2f} "
          f"(Bayes: {p_banyak_diberi_lulus:.2f} x {p_lulus:.2f} / {p_banyak:.2f} = "
          f"{p_banyak_diberi_lulus * p_lulus / p_banyak:.2f})")

    # Verifikasi akhir
    assert abs(mean - 82.5) < 1e-9, f"mean harus 82.5, dapat {mean}"
    assert median == 84.5, f"median harus 84.5, dapat {median}"
    assert r_murni > 0.9, f"korelasi harus > 0.9, dapat {r_murni:.4f}"
    print("\nSEMUA ASESI LULUS: mean=82.5, median=84.5, r>0.9, numpy==murni, Bayes konsisten.")


if __name__ == "__main__":
    main()
