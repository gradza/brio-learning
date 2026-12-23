"""Evaluasi AI bertanggung jawab: akurasi per irisan pengguna.

Data contoh klasifikasi maksud layanan pelanggan berbahasa Indonesia.
Akurasi keseluruhan ~89% terlihat sehat, tetapi menyembunyikan irisan
pengguna dialek daerah (60%) dan bahasa informal (65%) — rata-rata
tertimbang didominasi irisan terbesar. Tabel dihitung dari data contoh,
bukan diketik manual.
"""
import sys

# irisan: (benar, total) dari set evaluasi contoh
SLICES = {
    "Bahasa formal": (4800, 5000),
    "Bahasa informal/slang": (650, 1000),
    "Dialek daerah": (180, 300),
}


def main() -> int:
    total_correct = sum(c for c, _ in SLICES.values())
    total = sum(n for _, n in SLICES.values())
    overall = total_correct / total

    print(f"{'irisan pengguna':<26} {'benar/total':>12} {'akurasi':>8}")
    accuracies = {}
    for name, (correct, n) in SLICES.items():
        acc = correct / n
        accuracies[name] = acc
        print(f"{name:<26} {correct:>5}/{n:<6} {acc:>7.1%}")
    print(f"{'KESELURUHAN':<26} {total_correct:>5}/{total:<6} {overall:>7.1%}")

    worst_name = min(accuracies, key=accuracies.get)
    worst = accuracies[worst_name]
    # Bukti rata-rata menyembunyikan irisan buruk:
    assert len(SLICES) >= 3
    assert overall > 0.89, overall            # terlihat "hampir 90%"
    assert worst == 0.60                      # irisan terburuk hanya 60%
    assert overall - worst > 0.29             # selisih > 29 poin persen
    # Irisan formal = 79% data, jadi mendominasi rata-rata tertimbang.
    assert SLICES["Bahasa formal"][1] / total > 0.75
    print(f"\nkesimpulan: akurasi keseluruhan {overall:.1%} menyembunyikan "
          f"irisan '{worst_name}' di {worst:.0%} "
          f"(selisih {overall - worst:.1%} poin) karena irisan formal "
          f"mendominasi {SLICES['Bahasa formal'][1] / total:.0%} data.")
    print("keputusan: jangan rilis berdasar rata-rata; tambah data latih "
          "informal+dialek, target tiap irisan >= 85% sebelum rilis.")
    print("PASS lesson-526-evaluasi-ai-bertanggung-jawab")
    return 0


if __name__ == "__main__":
    sys.exit(main())
