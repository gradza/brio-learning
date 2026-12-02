# Skor 1-5 per kriteria (5 = terbaik) untuk 3 skenario
kriteria = ['Kecepatan awal', 'Skala tim', 'Skala beban', 'Ketahanan gagal', 'Biaya operasi']
skor = {
    'Monolith':        [5, 2, 2, 2, 5],
    'Modular monolith':[4, 4, 3, 3, 4],
    'Microservices':  [2, 5, 5, 4, 2],
}
bobot = [0.25, 0.2, 0.2, 0.2, 0.15]
def total(s): return sum(a * b for a, b in zip(s, bobot))
hasil = sorted(((k, round(total(v), 2)) for k, v in skor.items()), key=lambda x: -x[1])
print('L63R3 skor tertimbang (bobot umum):', hasil)
assert hasil[0][1] == hasil[1][1] == 3.6  # seri — bukan kemenangan mutlak
print('L63R3 kesimpulan: SERI 3.6 — modular monolith vs microservices; pilihan tergantung bobot tim/beban, bukan mutlak')
print('L63R3 PASS')
