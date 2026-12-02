"""L72 Ronde 2 — latihan BARU: persentil p50/p90/p95 + IQR deteksi outlier (numpy cross-check)."""
import statistics
import numpy as np
waktu = [1.2, 0.9, 1.5, 1.1, 2.0, 1.3, 0.8, 1.7, 1.4, 1.0,
         1.6, 1.2, 0.9, 2.2, 1.1, 1.8, 1.3, 1.0, 1.5, 1.4,
         2.4, 0.9, 1.2, 1.6, 1.1, 1.9, 1.3, 1.5, 1.0, 1.7, 15.0]
arr = np.array(waktu)
p50, p90, p95 = np.percentile(arr, [50, 90, 95])
print(f"p50={p50:.2f} p90={p90:.2f} p95={p95:.2f} (p95 {p95:.2f} jauh di atas p90 -> ekor panjang)")
assert abs(p50 - statistics.median(waktu)) < 1e-9
# IQR
q1, q3 = np.percentile(arr, [25, 75])
iqr = q3 - q1
batas = q3 + 1.5 * iqr
outlier = [x for x in waktu if x > batas]
print(f"Q1={q1:.2f} Q3={q3:.2f} IQR={iqr:.2f} batas atas={batas:.2f} -> outlier terdeteksi: {outlier}")
assert outlier == [15.0]
print("PASS Ronde 2: p50/p90/p95 + aturan IQR 1.5 mendeteksi tepat 15.0 sebagai outlier.")
