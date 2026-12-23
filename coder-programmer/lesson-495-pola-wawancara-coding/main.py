# 495 Pola wawancara coding — two-sum: brute force vs hashmap.
# Timer fase klarifikasi/brute/optimasi/uji dicatat, kasus tepi
# kosong/duplikat/tanpa solusi, kompleksitas terukur pada n besar.
import time


def two_sum_brute(nums, target):
    # O(n^2): periksa semua pasangan. Kembalikan (indeks, jumlah_perbandingan).
    banding = 0
    for i in range(len(nums)):
        for j in range(i + 1, len(nums)):
            banding += 1
            if nums[i] + nums[j] == target:
                return (i, j), banding
    return None, banding


def two_sum_hashmap(nums, target):
    # O(n): ingat nilai yang sudah dilihat.
    terlihat = {}
    langkah = 0
    for i, x in enumerate(nums):
        langkah += 1
        if target - x in terlihat:
            return (terlihat[target - x], i), langkah
        terlihat[x] = i
    return None, langkah


def main():
    fase = {}  # timer per fase wawancara (detik, terukur)

    # Fase 1: klarifikasi — catat asumsi sebelum ngoding.
    t0 = time.perf_counter()
    asumsi = ["tepat satu solusi atau None", "elemen tidak dipakai dua kali",
              "kembalikan indeks", "duplikat boleh"]
    fase["klarifikasi"] = time.perf_counter() - t0
    assert len(asumsi) == 4

    # Fase 2: brute force dulu (solusi benar, lalu optimasi).
    t0 = time.perf_counter()
    assert two_sum_brute([2, 7, 11, 15], 9)[0] == (0, 1)
    fase["brute"] = time.perf_counter() - t0

    # Fase 3: optimasi hashmap, hasil sama.
    t0 = time.perf_counter()
    assert two_sum_hashmap([2, 7, 11, 15], 9)[0] == (0, 1)
    fase["optimasi"] = time.perf_counter() - t0

    # Fase 4: uji kasus tepi.
    t0 = time.perf_counter()
    kasus = [
        ([], 9, None),                 # kosong
        ([5], 10, None),               # satu elemen, tidak dipakai 2x
        ([3, 3], 6, (0, 1)),           # duplikat
        ([1, 2, 3], 100, None),        # tanpa solusi
        ([-1, -2, -3], -5, (1, 2)),   # negatif
        ([0, 4, 3, 0], 0, (0, 3)),     # nol duplikat
    ]
    for nums, target, harap in kasus:
        assert two_sum_brute(nums, target)[0] == harap, (nums, target)
        assert two_sum_hashmap(nums, target)[0] == harap, (nums, target)
    fase["uji"] = time.perf_counter() - t0

    # Kompleksitas terukur: n besar, solusi di ujung (kasus terburuk brute).
    n = 4000
    nums = list(range(n))
    target = (n - 1) + (n - 2)
    t0 = time.perf_counter()
    hasil_b, banding_b = two_sum_brute(nums, target)
    waktu_b = time.perf_counter() - t0
    t0 = time.perf_counter()
    hasil_h, langkah_h = two_sum_hashmap(nums, target)
    waktu_h = time.perf_counter() - t0
    assert hasil_b == hasil_h == (n - 2, n - 1)
    assert banding_b > n * n // 4          # ~n^2/2 perbandingan
    assert langkah_h == n                  # tepat n langkah
    assert waktu_h < waktu_b

    print("495 Pola wawancara coding (two-sum)")
    print("  asumsi klarifikasi: " + "; ".join(asumsi))
    print("  timer fase: " + ", ".join(f"{k}={v*1000:.2f}ms" for k, v in fase.items()))
    print(f"  kasus tepi lulus: {len(kasus)} (kosong/duplikat/tanpa solusi/negatif/nol)")
    print(f"  n={n}: brute {banding_b:,} perbandingan {waktu_b*1000:.0f}ms O(n^2) "
          f"vs hashmap {langkah_h:,} langkah {waktu_h*1000:.1f}ms O(n)")
    print(f"  percepatan terukur: {waktu_b/max(waktu_h,1e-9):.0f}x")
    print("OK 495 klarifikasi->brute->optimasi->uji, hashmap O(n) terbukti terukur")


if __name__ == '__main__':
    main()
