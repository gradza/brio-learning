"""Review 525 r2: monitor drift model (seed 42) + skenario sehat = Hijau."""
import json, random, statistics

def buat(n, usia_mu, trans_mu, missing_p, rng):
    rows = []
    for _ in range(n):
        usia = None if rng.random() < missing_p else rng.gauss(usia_mu, 8)
        trans = max(0, round(rng.gauss(trans_mu, 2)))
        rows.append((usia, trans))
    return rows

def ringkas(rows):
    usia = [u for u, _ in rows if u is not None]
    return {
        "usia_mean": round(statistics.mean(usia), 2),
        "usia_sd": round(statistics.pstdev(usia), 2),
        "trans_mean": round(statistics.mean(t for _, t in rows), 2),
        "missing_pct": round(100 * sum(u is None for u, _ in rows) / len(rows), 1),
        "positif_pct": round(100 * sum(t >= 4 for _, t in rows) / len(rows), 1),
    }

def nilai(ref, prod):
    warn = []
    if abs(prod["usia_mean"] - ref["usia_mean"]) / ref["usia_mean"] > 0.20:
        warn.append("rata-rata usia berubah >20%")
    if abs(prod["trans_mean"] - ref["trans_mean"]) / ref["trans_mean"] > 0.20:
        warn.append("rata-rata transaksi berubah >20%")
    if prod["missing_pct"] > 5:
        warn.append("missing value >5%")
    if abs(prod["positif_pct"] - ref["positif_pct"]) > 10:
        warn.append("proporsi prediksi positif berubah >10 poin")
    status = "Hijau" if not warn else ("Kuning" if len(warn) == 1 else "Merah")
    return status, warn

def main():
    rng = random.Random(42)
    ref = ringkas(buat(1000, 35, 5, 0.01, rng))
    prod = ringkas(buat(1000, 48, 3, 0.12, rng))
    status, warn = nilai(ref, prod)
    laporan = {"model": "v3", "data_referensi": "ref-2026-12-22", "waktu": "2026-12-27T16:30+07:00",
               "status": status, "referensi": ref, "produksi": prod, "peringatan": warn,
               "keputusan": "investigasi + kumpulkan label baru; jangan retrain membabi buta "
                            "karena drift bisa dari bug pipeline (missing 12%)"}
    print(json.dumps(laporan, indent=2, ensure_ascii=False))
    assert status == "Merah" and len(warn) >= 2
    rng2 = random.Random(42)
    ref2 = ringkas(buat(1000, 35, 5, 0.01, rng2))
    sehat = ringkas(buat(1000, 35, 5, 0.01, rng2))
    status2, warn2 = nilai(ref2, sehat)
    print("skenario sehat:", sehat, "status:", status2, warn2)
    assert status2 == "Hijau"
    print("PASS 525-r2: drift terdeteksi Merah, distribusi sama Hijau (bukan alarm palsu permanen)")

if __name__ == "__main__":
    main()
