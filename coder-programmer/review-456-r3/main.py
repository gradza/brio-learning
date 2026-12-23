# 456 Statistik Dasar (review ronde 3): membongkar rata-rata regional latensi.
import math
Jakarta = [112,118,121,125,130,132,138,140,145,148,152,155,160,165,170,175,180,188,195,210]
Surabaya = [190,205,215,230,245,260,280,300,330,380]
Makassar = [420,480,530,590,650,720,810,920,1100,1500]
def percentile(data, p):
    s = sorted(data)
    return s[math.ceil(p / 100 * len(s)) - 1]  # nearest-rank
def ringkasan(data):
    s = sorted(data); n = len(s)
    median = s[n // 2] if n % 2 else (s[n // 2 - 1] + s[n // 2]) / 2
    return {"n": n, "mean": round(sum(s) / n, 1), "median": median,
            "p95": percentile(s, 95), "maks": s[-1],
            "pct_diatas_500": round(100 * sum(1 for x in s if x > 500) / n, 1)}
wilayah = {"Jakarta": Jakarta, "Surabaya": Surabaya, "Makassar": Makassar}
hasil = {k: ringkasan(v) for k, v in wilayah.items()}
gabungan = ringkasan(Jakarta + Surabaya + Makassar)
for k, r in hasil.items(): print(k, r)
print("Gabungan", gabungan)
rata_p95_regional = sum(r["p95"] for r in hasil.values()) / 3
print(f"rata-rata p95 regional={rata_p95_regional:.1f} vs p95 gabungan sebenarnya={gabungan['p95']}")
assert rata_p95_regional != gabungan["p95"]
def slo(r): return r["p95"] <= 500 and r["pct_diatas_500"] <= 5
for k, r in hasil.items(): print(f"SLO {k}: {'LULUS' if slo(r) else 'GAGAL'}")
print(f"SLO gabungan: {'LULUS' if slo(gabungan) else 'GAGAL'}")
assert slo(hasil["Jakarta"]) and slo(hasil["Surabaya"]) and not slo(hasil["Makassar"])
print("""Kesimpulan: Makassar harus diprioritaskan karena p95 dan persentase di
atas 500 ms jauh melanggar SLO, sementara Jakarta dan Surabaya lulus.
Mean dan median gabungan terlihat moderat karena 30 dari 40 sampel berasal
dari wilayah cepat, sehingga ekor Makassar yang lambat tertutup mayoritas.
Persentil tidak boleh dirata-ratakan karena p95 adalah posisi dalam distribusi,
bukan nilai yang aditif antar kelompok berukuran dan sebaran berbeda.
Keterbatasannya, sampel Surabaya dan Makassar hanya 10 sehingga p95-nya
sebenarnya hampir sama dengan nilai maksimum dan sangat tidak stabil.
Perlu sampel lebih besar per wilayah sebelum menetapkan target perbaikan.""")
print("456 r3 PASS: percentile nearest-rank, ringkasan per wilayah+gabungan, SLO dinilai")
