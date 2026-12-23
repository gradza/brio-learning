# Lesson 514 - Optimasi: cari duplikat dengan list vs set, 50.000 angka.
import time

N = 50_000
# 50.000 angka dengan 1.000 nilai unik -> 49.000 kemunculan duplikat.
# (Modulo 1.000 menjaga versi list tetap selesai dalam hitungan detik;
#  dengan 50.000 nilai unik, versi list O(n^2) akan jauh lebih lambat lagi.)
data = [(i * 37) % 1000 for i in range(N)]
assert len(data) == N


def duplicates_with_list(numbers):
    # seen berupa list: `x in seen` memindai dari awal -> O(len(seen)) per cek.
    seen = []
    dups = []
    for x in numbers:
        if x in seen:
            if x not in dups:
                dups.append(x)
        else:
            seen.append(x)
    return sorted(dups)


def duplicates_with_set(numbers):
    # seen berupa set: `x in seen` memakai hash -> rata-rata O(1) per cek.
    seen = set()
    dups = set()
    for x in numbers:
        if x in seen:
            dups.add(x)
        else:
            seen.add(x)
    return sorted(dups)


def timed(fn, numbers):
    start = time.perf_counter()
    result = fn(numbers)
    return result, time.perf_counter() - start


list_dups, list_time = timed(duplicates_with_list, data)
set_dups, set_time = timed(duplicates_with_set, data)

print(f"Data: {N:,} angka, nilai unik {len(set(data)):,}, "
      f"nilai yang berduplikat {len(set_dups):,}")
print(f"list : {list_time:.4f} detik")
print(f"set  : {set_time:.4f} detik")
if set_time > 0:
    print(f"set lebih cepat ~{list_time / set_time:.1f}x pada data ini")

# Hasil harus identik; yang beda hanya biaya mencarinya.
assert list_dups == set_dups
assert len(set_dups) == 1000  # semua nilai 0..999 muncul berkali-kali
assert set_time < list_time, "set seharusnya menang telak di ukuran ini"

print("\nOK lesson 514: hasil list == set, waktu terukur, assert lulus.")
