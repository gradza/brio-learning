# 450 Big-O (review ronde 2): audit bottleneck dua input, prediksi vs ukur operasi.
# Prediksi: naif O(n*m) ruang O(1); set O(n+m) ruang O(n). n=m digandakan ->
# naif naik ~4x, set naik ~2x.
def naif(A, B):
    ops, sama = 0, []
    for a in A:
        for b in B:
            ops += 1
            if a == b: sama.append(a)
    return sama, ops

def versi_set(A, B):
    s = set(A); ops = len(A); sama = []
    for b in B:
        ops += 1
        if b in s: sama.append(b)
    return sama, ops

print(f"{'n=m':>6} {'naif ops':>10} {'rasio':>6} {'set ops':>9} {'rasio':>6}")
prev = None
for n in (500, 1000, 2000):
    A = list(range(n)); B = list(range(n // 2, n // 2 + n))
    s1, o1 = naif(A, B); s2, o2 = versi_set(A, B)
    assert sorted(s1) == sorted(s2) == list(range(n // 2, n))
    assert o1 == n * n and o2 == 2 * n
    r1 = o1 / prev[0] if prev else 0; r2 = o2 / prev[1] if prev else 0
    if prev: assert abs(r1 - 4) < 0.01 and abs(r2 - 2) < 0.01
    print(f"{n:>6} {o1:>10} {r1:>6.2f} {o2:>9} {r2:>6.2f}")
    prev = (o1, o2)

# m tetap 10, n membesar: naif 10n vs set n+10 -> keduanya linear di n,
# selisih hanya konstanta ~10x, bukan lagi kuadratik vs linear.
for n in (1000, 10000, 100000):
    A = list(range(n)); B = list(range(10))
    _, o1 = naif(A, B); _, o2 = versi_set(A, B)
    print(f"m=10 n={n}: naif={o1} set={o2} rasio={o1/o2:.1f}x")
    assert o1 == 10 * n and o2 == n + 10
print("""Analisis: rasio terukur cocok prediksi (naif 4x, set 2x per penggandaan).
Versi Set menukar memori ekstra O(n) demi menghindari perbandingan berulang.
Naif tetap masuk akal bila kedua array sangat kecil, memori sangat terbatas,
atau kesederhanaan lebih penting daripada kecepatan. Jika m tetap 10, naif
menjadi O(10n)=O(n) sehingga keunggulan set menyusut jadi faktor konstanta.""")
print("450 r2 PASS: prediksi 4x vs 2x terverifikasi counter, kasus m tetap dianalisis")
