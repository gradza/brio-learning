"""477 MLOps: metadata versi, gerbang rilis metrik, deteksi drift mean fitur."""
import json, random
from pathlib import Path
meta = json.loads((Path(__file__).parent / "metadata.json").read_text())
for kunci in ("model", "data_version", "params", "metrics"):
    assert kunci in meta, f"metadata harus memuat {kunci}"

AMBANG = 0.85
def boleh_rilis(m):
    return m["metrics"]["akurasi"] >= AMBANG
assert boleh_rilis(meta) is True
buruk = dict(meta, metrics={"akurasi": 0.80, "f1": 0.78})
assert boleh_rilis(buruk) is False, "metrik di bawah ambang harus ditahan"

random.seed(7)
def mean(xs):
    return sum(xs) / len(xs)
data_normal = [random.gauss(10.0, 2.0) for _ in range(1000)]   # sama dgn train
data_geser = [random.gauss(14.0, 2.0) for _ in range(1000)]    # mean bergeser 2 sigma
def drift(xs):
    # drift bila |mean baru - mean train| > 0,5 * std train
    return abs(mean(xs) - meta["feature_mean_train"]) > 0.5 * meta["feature_std_train"]
assert drift(data_normal) is False
assert drift(data_geser) is True, "pergeseran mean fitur harus terdeteksi"
print(f"mean normal={mean(data_normal):.2f} mean geser={mean(data_geser):.2f} train={meta['feature_mean_train']}")
print("OK 477: metadata+gerbang rilis+deteksi drift benar")
