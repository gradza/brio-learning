"""MLOps: catatan versi model + cek drift satu fitur (stdlib-only).

Registry versi mencatat data, parameter, metrik, dan tanggal tiap model.
Cek drift membandingkan rata-rata fitur produksi terhadap baseline latih;
pergeseran relatif melewati ambang 10% memicu peringatan. Diuji pada data
normal (tidak drift) dan data drift (peringatan menyala).
"""
import statistics
import sys

REGISTRY = [
    {"version": "v1.2.0", "date": "2026-12-10",
     "data": "transaksi-2026-09..11 (1,2 jt baris, snapshot dvc:a91f)",
     "params": {"lr": 0.05, "max_depth": 6, "n_estimators": 400},
     "metrics": {"auc": 0.913, "f1": 0.842}},
    {"version": "v1.3.0", "date": "2026-12-20",
     "data": "transaksi-2026-09..12-15 (1,45 jt baris, snapshot dvc:b207)",
     "params": {"lr": 0.03, "max_depth": 7, "n_estimators": 600},
     "metrics": {"auc": 0.927, "f1": 0.861}},
]

DRIFT_THRESHOLD = 0.10  # pergeseran rata-rata relatif > 10% = peringatan


def check_drift(feature: str, baseline: list[float],
                production: list[float]) -> dict:
    base_mean = statistics.fmean(baseline)
    prod_mean = statistics.fmean(production)
    shift = abs(prod_mean - base_mean) / abs(base_mean)
    return {"feature": feature, "baseline_mean": base_mean,
            "production_mean": prod_mean, "relative_shift": shift,
            "warning": shift > DRIFT_THRESHOLD}


def main() -> int:
    # Registry lengkap: tiap versi punya data, parameter, metrik, tanggal.
    for entry in REGISTRY:
        assert all(k in entry for k in ("version", "date", "data", "params", "metrics"))
        print(f"{entry['version']} ({entry['date']}) data={entry['data']} "
              f"params={entry['params']} metrik={entry['metrics']}")
    latest = REGISTRY[-1]
    assert latest["metrics"]["auc"] > REGISTRY[0]["metrics"]["auc"]

    # Fitur: nilai transaksi rata-rata (ribu rupiah) saat latih.
    baseline = [148, 152, 149, 151, 150, 147, 153, 150, 149, 151]
    normal = [150, 149, 152, 148, 151, 150, 149, 152, 150, 148]
    drifted = [185, 190, 178, 192, 188, 181, 195, 187, 189, 184]  # musim liburan

    ok = check_drift("nilai_transaksi_rb", baseline, normal)
    bad = check_drift("nilai_transaksi_rb", baseline, drifted)
    print(f"normal: rata-rata {ok['production_mean']:.1f} vs baseline "
          f"{ok['baseline_mean']:.1f}, geser {ok['relative_shift']:.1%} "
          f"-> peringatan={ok['warning']}")
    print(f"drift : rata-rata {bad['production_mean']:.1f} vs baseline "
          f"{bad['baseline_mean']:.1f}, geser {bad['relative_shift']:.1%} "
          f"-> peringatan={bad['warning']}")
    assert ok["warning"] is False
    assert bad["warning"] is True
    assert bad["relative_shift"] > 0.20
    print(f"ambang peringatan {DRIFT_THRESHOLD:.0%}: normal lolos, drift tertangkap")
    print("PASS lesson-525-mlops")
    return 0


if __name__ == "__main__":
    sys.exit(main())
