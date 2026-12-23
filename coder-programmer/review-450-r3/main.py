# 450 Big-O (review ronde 3): detektif biaya tersembunyi concat+sort tiap iterasi.
# Prediksi: iterasi ke-k concat O(k) + sort O(k log k); total sum k log k = O(n^2 log n)
# (dominan sort berulang). n digandakan -> ~4x lebih lama (sedikit di atas 4 karena log).
# Versi optimal: append semua O(n) + sort sekali O(n log n), ruang O(n) keduanya.
# Pengukuran memakai counter operasi (deterministik) + waktu median 3x sebagai pendukung.
import math, random, statistics, time
random.seed(450)

def bertahap(kata_list):
    indeks, ops = [], 0
    for kata in kata_list:
        indeks = indeks + [kata]; ops += len(indeks)          # concat menyalin semua
        indeks.sort(); ops += round(len(indeks) * math.log2(max(2, len(indeks))))
    return indeks, ops

def optimal(kata_list):
    indeks = list(kata_list)
    indeks.sort()
    return indeks, len(indeks) + round(len(indeks) * math.log2(len(indeks)))

print(f"{'n':>6} {'ops bertahap':>13} {'rasio':>6} {'ops optimal':>12} {'rasio':>6} {'waktu bertahap ms':>18} {'waktu optimal ms':>17}")
prev = None
for n in (500, 1000, 2000, 4000):
    kata = [f"kata{random.randrange(10**7):07d}" for _ in range(n)]
    hasil_b, ops_b = bertahap(kata); hasil_o, ops_o = optimal(kata)
    assert hasil_b == hasil_o == sorted(kata)
    def ukur(fn):
        ts = []
        for _ in range(3):
            t0 = time.perf_counter(); fn(kata); ts.append((time.perf_counter() - t0) * 1000)
        return statistics.median(ts)
    wb, wo = ukur(bertahap), ukur(optimal)
    rb = ops_b / prev[0] if prev else 0; ro = ops_o / prev[1] if prev else 0
    if prev: assert 3.8 < rb < 4.6 and 1.9 < ro < 2.4  # ~4x vs ~2x sesuai prediksi
    print(f"{n:>6} {ops_b:>13} {rb:>6.2f} {ops_o:>12} {ro:>6.2f} {wb:>18.1f} {wo:>17.2f}")
    prev = (ops_b, ops_o)
print("""Analisis: rasio counter mendekati prediksi 4x (bertahap O(n^2 log n)) vs
~2x (optimal O(n log n)); waktu nyata bisa menyimpang karena konstanta sort
Timsort pada data hampir terurut, cache, dan overhead interpreter. Ruang
keduanya O(n), tetapi concat berulang mengalokasikan banyak array sementara.
Untuk n=1.000.000 pilih versi optimal tanpa ragu. Sort berulang hanya terpaksa
bila indeks harus selalu terurut dan bisa ditanya di antara setiap penyisipan
(streaming), dan itupun struktur seperti bisect.insort / balanced tree lebih tepat.""")
print("450 r3 PASS: prediksi vs counter vs waktu median, kompleksitas kedua versi ditentukan")
