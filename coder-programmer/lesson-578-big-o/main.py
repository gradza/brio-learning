
# Big-O: ukur jumlah operasi nyata, bukan menebak dari rasa.
import math
def ops_linear(n):            # satu loop O(n)
    return sum(1 for _ in range(n))
def ops_pasangan(n):          # loop bersarang semua pasangan O(n^2)
    c=0
    for i in range(n):
        for j in range(i+1,n): c+=1
    return c
def ops_binary(n):            # O(log n): langkah terburuk
    return math.floor(math.log2(n))+1 if n else 0
def ops_dict(n):              # akses dict rata-rata O(1)
    d={i:i*i for i in range(n)}; return 1 if d.get(n-1) is not None else 0
def ops_sorting(n):           # perbandingan sorting ~ n log n (model)
    return round(n*math.log2(n)) if n>1 else 0

if __name__ == "__main__":
    # Lima potongan + alasan satu kalimat (sesuai latihan):
    # 1 loop -> O(n): tiap elemen disentuh sekali.
    # loop bersarang pasangan -> O(n^2): ~n(n-1)/2 pasangan.
    # binary search -> O(log n): ruang pencarian separuh tiap langkah.
    # akses dict -> O(1) rata-rata: hash langsung ke ember.
    # sorting perbandingan -> O(n log n): batas bawah sorting umum.
    for n in (100, 1000, 10000):
        print(n, ops_linear(n), ops_pasangan(n), ops_binary(n), ops_dict(n), ops_sorting(n))
    assert ops_linear(10000)/ops_linear(100) == 100          # n naik 100x -> kerja 100x
    assert ops_pasangan(10000)/ops_pasangan(100) > 9000     # ~10000x, bukan 100x
    assert ops_binary(1024) == 11 and ops_binary(1048576) == 21
    assert ops_dict(10) == ops_dict(100000) == 1
    assert ops_sorting(1024) == 10240
    # Konstanta & kasus: any() berhenti dini (best case O(1)), tapi Big-O bicara pertumbuhan terburuk/rata-rata.
    assert any(x==0 for x in range(100000))  # ketemu di elemen pertama
    print("OK 578: pertumbuhan operasi terukur untuk 5 pola")
