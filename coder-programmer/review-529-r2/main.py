def analisis(nilai):
    lulus = remedial = gagal = tidak_valid = 0
    total = 0; tertinggi = None; terendah = None
    for i in range(len(nilai)):
        v = nilai[i]
        if v < 0 or v > 100:
            tidak_valid += 1; continue
        if v >= 75: lulus += 1
        elif v >= 60: remedial += 1
        else: gagal += 1
        total += v
        if tertinggi is None or v > tertinggi: tertinggi = v
        if terendah is None or v < terendah: terendah = v
    valid = lulus + remedial + gagal
    if valid == 0:
        return "Tidak ada nilai valid."
    return dict(lulus=lulus, remedial=remedial, gagal=gagal, tidak_valid=tidak_valid,
                rata_rata=round(total / valid, 2), tertinggi=tertinggi, terendah=terendah)

r = analisis([85, 58, 92, 74, -10, 67, 110, 75])
assert r == dict(lulus=3, remedial=2, gagal=1, tidak_valid=2, rata_rata=75.17, tertinggi=92, terendah=58), r
assert analisis([]) == "Tidak ada nilai valid."
assert analisis([-1, 101]) == "Tidak ada nilai valid."
# trace 3 iterasi pertama: i=0 v=85 lulus=1; i=1 v=58 gagal=1; i=2 v=92 lulus=2
print("529 r2 PASS", r)
