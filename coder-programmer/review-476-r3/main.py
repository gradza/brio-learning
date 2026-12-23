"""476 r3: eksperimen right-sizing autoscaling 2-6 instance kecil, pagar SLO.
Asumsi dinyatakan eksplisit; semua angka dihitung dari asumsi itu."""
import math, pathlib
HERE = pathlib.Path(__file__).parent
# Kondisi kini: 4 instance besar Rp12jt/bln (Rp3jt/instance), CPU puncak Senin 72%.
kapasitas_puncak = 4 * 0.72                 # satuan instance-besar terpakai saat puncak
# Instance kecil = 0,5 kapasitas besar, harga Rp1,5jt/bln (asumsi linear).
# Target utilisasi puncak <= 70% agar headroom untuk lonjakan.
butuh_kecil_puncak = math.ceil(kapasitas_puncak / 0.5 / 0.70)
assert abs(kapasitas_puncak - 2.88) < 1e-9 and butuh_kecil_puncak == 9
# Temuan penting: 9 > maks autoscaling 6 -> jadwal pra-sibuk WAJIB menaikkan
# batas/ukuran Senin 08.30, atau instance kecil dipilih 0,75 kapasitas.
butuh_kecil_075 = math.ceil(kapasitas_puncak / 0.75 / 0.70)
assert butuh_kecil_075 == 6
print(f"puncak memakai {kapasitas_puncak:.2f} satuan; instance 0,5 butuh {butuh_kecil_puncak} (>6, tidak cukup),")
print(f"instance 0,75 butuh {butuh_kecil_075} (=maks) -> pilih 0,75 + jadwal naik Senin 08.30")
# Biaya model: rata-rata 3 instance 0,75 (Rp2,25jt) di luar puncak, 6 saat puncak Senin.
biaya_baru = 3 * 2.25 + (6 - 3) * 2.25 * (2 / 168)   # tambahan 2 jam/minggu
hemat = 12 - biaya_baru
assert abs(biaya_baru - 6.83) < 0.01 and abs(hemat - 5.17) < 0.01
rollout = [
    "Hari 1-2: 1 instance kecil sejajar (canary ~10% traffic), guardrail aktif",
    "Hari 3-4: separuh kapasitas kecil + autoscaling 2-6, jadwal Senin diuji",
    "Hari 5-7: penuh; Senin 09.00 puncak pertama jadi gerbang go/no-go",
]
guardrail = "rollback otomatis bila p95 > 270ms 10 mnt, error > 0,1% 5 mnt, atau CPU > 85% 10 mnt"
# Simulasi 1: traffic 2,5x -> kebutuhan 2,88*2,5=7,2 satuan; maks 6x0,75=4,5 -> TIDAK cukup
assert kapasitas_puncak * 2.5 > 6 * 0.75
# Simulasi 2: 1 AZ mati saat puncak -> tersisa 4 dari 6 kecil = 3,0 satuan vs butuh 2,88 (tipis)
assert abs(4 * 0.75 - 3.0) < 1e-9 and 4 * 0.75 >= kapasitas_puncak
dok = "# Right-sizing autoscaling\n\n"
dok += f"Puncak {kapasitas_puncak:.2f} satuan; instance 0,75 x6 mencukupi pada target 70%.\n"
dok += "\n".join("- " + r for r in rollout) + f"\nGuardrail: {guardrail}.\n"
dok += ("Traffic 2,5x melampaui maks 6 instance: mitigasi naikkan batas maks + "
        "load shedding endpoint nonkritis. Satu AZ mati: kapasitas tersisa 3,0 vs "
        "butuh 2,88, lolos tipis tanpa headroom.\n")
dok += f"Keputusan GO bersyarat; hemat bersih ~Rp{hemat:.2f}jt/bulan. Tidak layak bila "
dok += "puncak Senin rutin melampaui model atau guardrail rollback terpicu 2x dalam 7 hari.\n"
(HERE / "right-sizing.md").write_text(dok)
print(f"biaya baru ~Rp{biaya_baru:.2f}jt vs Rp12jt, hemat ~Rp{hemat:.2f}jt/bulan; GO bersyarat")
print("476 r3 OK")
