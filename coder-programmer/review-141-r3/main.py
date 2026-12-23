"""Deteksi drift: PSI pendapatan, data hilang, status HIJAU/KUNING/MERAH.
Adaptasi jujur: random.gauss seed=42 (setara distribusi normal soal), tanpa NumPy."""
import math, random, statistics
rng = random.Random(42)
def batch(n, mu_pend, mu_skor, hilang=0.0):
    rows = []
    for _ in range(n):
        pend = None if rng.random() < hilang else rng.gauss(mu_pend, 1.5)
        rows.append({"usia": rng.gauss(35, 8), "pendapatan": pend,
                     "skor": rng.gauss(mu_skor, 10)})
    return rows

ref = batch(1000, 6, 50)
def stats(rows, k):
    v = [r[k] for r in rows if r[k] is not None]
    return statistics.mean(v), statistics.pstdev(v)
ref_stats = {k: stats(ref, k) for k in ("usia", "pendapatan", "skor")}
# 10 bin kuantil referensi pendapatan
pend_ref = sorted(r["pendapatan"] for r in ref)
batas = [pend_ref[int(len(pend_ref) * q / 10)] for q in range(1, 10)]
def proporsi(nilai):
    hitung = [0] * 10
    for v in nilai:
        i = sum(1 for b in batas if v > b); hitung[i] += 1
    return [max(h / len(nilai), 0.0001) for h in hitung]
prop_ref = proporsi(pend_ref)
def psi(rows):
    nilai = [r["pendapatan"] for r in rows if r["pendapatan"] is not None]
    return sum((a - r) * math.log(a / r) for a, r in zip(proporsi(nilai), prop_ref))

def status_monitoring(rows):
    hilang = 100 * sum(1 for r in rows if r["pendapatan"] is None) / len(rows)
    p = psi(rows)
    geser = {k: abs(stats(rows, k)[0] - ref_stats[k][0]) / ref_stats[k][1]
             for k in ref_stats}
    mu_p, sd_p = ref_stats["pendapatan"]; mu_s, sd_s = ref_stats["skor"]
    positif = [0.6 * (r["pendapatan"] - mu_p) / sd_p + 0.4 * (r["skor"] - mu_s) / sd_s > 0
               for r in rows if r["pendapatan"] is not None]
    pct_pos = 100 * sum(positif) / len(positif)
    if p > 0.2 or hilang > 10: status = "MERAH"
    elif p >= 0.1 or max(geser.values()) > 0.5: status = "KUNING"
    else: status = "HIJAU"
    return status, {"psi": round(p, 3), "hilang_persen": round(hilang, 1),
                    "geser_sd": {k: round(v, 2) for k, v in geser.items()},
                    "prediksi_positif_persen": round(pct_pos, 1)}

hasil = {}
for nama, rows in [("normal", batch(500, 6, 50)), ("drift_ringan", batch(500, 6.8, 50)),
                   ("drift_berat", batch(500, 9, 35, hilang=0.15))]:
    hasil[nama] = status_monitoring(rows); print(nama, hasil[nama])
assert hasil["normal"][0] != "MERAH" and hasil["drift_berat"][0] == "MERAH"
print("141-r3 OK: normal bukan MERAH, drift berat MERAH dengan metrik pemicu")
