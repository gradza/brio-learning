"""Tes kesetaraan refactor — L31 Clean Code, Putaran 1.

Membuktikan hasil r1_kotor.t() == r1_bersih.hitung_total_belanja()
untuk beberapa kasus uji, termasuk kasus batas:
1. belanja biasa di atas ambang diskon (Rp155.000)
2. belanja di bawah ambang (Rp50.000, tanpa diskon)
3. daftar kosong (Rp0)
4. tepat di ambang Rp100.000 (syarat > , jadi TANPA diskon)
5. satu barang saja, di atas ambang
Jalankan: python3 r1_test.py
"""

from r1_kotor import t as hitung_total_kotor
from r1_bersih import hitung_total_belanja

KASUS_UJI = [
    ("di atas ambang diskon", [(50000, 2), (25000, 1), (10000, 3)]),
    ("di bawah ambang diskon", [(25000, 2)]),
    ("daftar kosong", []),
    ("tepat di ambang Rp100.000", [(50000, 2)]),
    ("satu barang di atas ambang", [(200000, 1)]),
]

lolos = 0
for nama_kasus, daftar_belanja in KASUS_UJI:
    hasil_kotor = hitung_total_kotor(daftar_belanja)
    hasil_bersih = hitung_total_belanja(daftar_belanja)
    sama = abs(hasil_kotor - hasil_bersih) < 0.01
    status = "LOLOS" if sama else "GAGAL"
    if sama:
        lolos += 1
    print(f"[{status}] {nama_kasus}: kotor={hasil_kotor} bersih={hasil_bersih}")

print(f"\n{lolos}/{len(KASUS_UJI)} kasus uji lolos — refactor tidak mengubah hasil.")
assert lolos == len(KASUS_UJI), "Ada kasus yang hasilnya berbeda!"
