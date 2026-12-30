def validasi_nilai(n): return isinstance(n,(int,float)) and 0<=n<=100
def hitung_rata_rata(d): return sum(d)/len(d) if d else None
def tentukan_grade(r): return "A" if r>=90 else "B" if r>=75 else "C" if r>=60 else "D"
def buat_laporan(nama,d):
    r=hitung_rata_rata(d)
    return f"{nama}: rata-rata {r} grade {tentukan_grade(r) if r is not None else '-'}"
def hitung_jumlah_lulus(d,batas=60): return sum(1 for n in d if n>=batas)
def main(): print(buat_laporan("Ani",[90,80,70]))
assert hitung_rata_rata([]) is None
assert tentukan_grade(90)=="A" and tentukan_grade(60)=="C" and tentukan_grade(59)=="D"
assert not validasi_nilai(-1) and not validasi_nilai(101) and validasi_nilai(100)
assert hitung_jumlah_lulus([90,59,60])==2
assert "grade B" in buat_laporan("Ani",[90,80,70])
main(); print("530 r3 PASS 5+ assert, fungsi murni tanpa print/input/global")
