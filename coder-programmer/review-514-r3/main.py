"""Review 514 r3 (reviewId 397): prefix sum vs naif.

seed 42, 60000 angka, 1500 query (l, r) inklusif.
Naif: sum(data[l:r+1]) per query. Prefix: bangun sekali, query O(1).
Verifikasi 20 query sama; median 3x perf_counter (prefix termasuk bangun);
memori sys.getsizeof; ulangi dengan 5 query. Stdlib only, assert.
"""
import random
import statistics
import sys
import time

N, Q = 60_000, 1_500


def buat_data_query():
    rng = random.Random(42)
    data = [rng.randint(0, 100) for _ in range(N)]
    queries = []
    for _ in range(Q):
        a, b = rng.randrange(N), rng.randrange(N)
        queries.append((min(a, b), max(a, b)))
    return data, queries


def naif(data, queries):
    return [sum(data[l:r + 1]) for l, r in queries]


def bangun_prefix(data):
    prefix = [0] * (len(data) + 1)
    for i, x in enumerate(data):
        prefix[i + 1] = prefix[i] + x
    return prefix


def prefix_query(prefix, queries):
    return [prefix[r + 1] - prefix[l] for l, r in queries]


def median_waktu(fn, ulangan=3):
    waktu = []
    hasil = None
    for _ in range(ulangan):
        t0 = time.perf_counter()
        hasil = fn()
        waktu.append(time.perf_counter() - t0)
    return statistics.median(waktu), hasil


def main():
    data, queries = buat_data_query()
    assert len(data) == N and len(queries) == Q

    # Verifikasi 20 query pertama: naif == prefix.
    prefix = bangun_prefix(data)
    cek_naif = naif(data, queries[:20])
    cek_prefix = prefix_query(prefix, queries[:20])
    assert cek_naif == cek_prefix, (cek_naif, cek_prefix)
    print(f"verifikasi 20 query OK, contoh hasil[:5]={cek_prefix[:5]}")

    t_naif, hasil_naif = median_waktu(lambda: naif(data, queries))
    # Prefix diukur termasuk biaya membangun prefix-nya.
    t_prefix, hasil_prefix = median_waktu(
        lambda: prefix_query(bangun_prefix(data), queries)
    )
    assert hasil_naif == hasil_prefix
    print(f"1500 query: naif median {t_naif * 1000:.1f} ms | "
          f"prefix (termasuk bangun) median {t_prefix * 1000:.1f} ms | "
          f"prefix {t_naif / t_prefix:.1f}x lebih cepat")
    assert t_prefix < t_naif, "prefix harus menang di 1500 query"

    mem_data, mem_prefix = sys.getsizeof(data), sys.getsizeof(prefix)
    print(f"memori getsizeof: data={mem_data} B, prefix={mem_prefix} B "
          f"(prefix {mem_prefix / mem_data:.2f}x data; belum termasuk objek int di dalamnya)")

    # Ulangi dengan hanya 5 query: biaya bangun prefix tidak lagi tertutup.
    lima = queries[:5]
    t5_naif, h5_naif = median_waktu(lambda: naif(data, lima))
    t5_prefix, h5_prefix = median_waktu(
        lambda: prefix_query(bangun_prefix(data), lima)
    )
    assert h5_naif == h5_prefix == hasil_prefix[:5]
    print(f"5 query: naif median {t5_naif * 1000:.2f} ms | "
          f"prefix (termasuk bangun) median {t5_prefix * 1000:.2f} ms")

    print("PASS 514: 20 query terverifikasi sama, prefix menang di 1500 query, "
          "5 query menunjukkan biaya bangun tidak tertutup")


if __name__ == "__main__":
    main()
