"""Lesson 594 — Coin change rekursif vs memoization, koin [1, 3, 4], nilai 6."""
import math

KOIN = [1, 3, 4]
NILAI = 6


def coin_change_naif(nilai, koin, penghitung):
    """Jumlah koin minimum, rekursi polos: submasalah sama dihitung ulang."""
    penghitung[0] += 1
    if nilai == 0:
        return 0
    if nilai < 0:
        return math.inf
    return 1 + min(coin_change_naif(nilai - k, koin, penghitung) for k in koin)


def coin_change_memo(nilai, koin, penghitung, memo=None):
    """Sama, tetapi hasil submasalah disimpan; kembalikan (jumlah, kombinasi)."""
    if memo is None:
        memo = {}
    penghitung[0] += 1
    if nilai == 0:
        return (0, [])
    if nilai < 0:
        return (math.inf, None)
    if nilai in memo:
        return memo[nilai]
    terbaik = (math.inf, None)
    for k in koin:
        jumlah, kombinasi = coin_change_memo(nilai - k, koin, penghitung, memo)
        if kombinasi is not None and jumlah + 1 < terbaik[0]:
            terbaik = (jumlah + 1, [k] + kombinasi)
    memo[nilai] = terbaik
    return terbaik


if __name__ == "__main__":
    hitung_naif = [0]
    hasil_naif = coin_change_naif(NILAI, KOIN, hitung_naif)

    hitung_memo = [0]
    hasil_memo, kombinasi = coin_change_memo(NILAI, KOIN, hitung_memo)

    print(f"Koin {KOIN}, nilai {NILAI}")
    print(f"Rekursif naif : {hasil_naif} koin, {hitung_naif[0]} panggilan fungsi")
    print(f"Memoization   : {hasil_memo} koin {kombinasi}, "
          f"{hitung_memo[0]} panggilan fungsi")

    # Jawaban benar: 2 koin (3+3), bukan greedy 4+1+1 (3 koin).
    assert hasil_naif == 2
    assert hasil_memo == 2
    assert sorted(kombinasi) == [3, 3] and sum(kombinasi) == NILAI
    # Memoization memangkas panggilan karena submasalah berulang
    # (mis. nilai 2 dan 3 dicapai lewat banyak jalur) cukup dihitung sekali.
    assert hitung_memo[0] < hitung_naif[0]
    print(f"PASS lesson 594: hasil sama 2 koin (3+3), panggilan "
          f"{hitung_naif[0]} -> {hitung_memo[0]} dengan memoization.")
