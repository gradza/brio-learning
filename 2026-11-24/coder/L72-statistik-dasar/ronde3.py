"""L72 Ronde 3 — latihan BARU: bandingkan 2 versi halaman (A vs B) dengan mean/median + simpulan."""
import statistics
# Waktu muat versi A (lama) vs B (baru, dioptimasi) — 12 sampel masing-masing
A = [2.1, 2.4, 1.9, 2.3, 2.0, 2.5, 2.2, 1.8, 2.4, 2.1, 2.3, 2.0]
B = [1.1, 1.3, 1.0, 1.4, 1.2, 1.1, 1.5, 1.0, 1.3, 1.2, 1.1, 1.4]
for label, d in (('A', A), ('B', B)):
    print(f"Versi {label}: mean={statistics.mean(d):.3f} median={statistics.median(d):.3f} std={statistics.stdev(d):.3f}")
selisih = statistics.mean(A) - statistics.mean(B)
print(f"Perbaikan rata-rata: {selisih:.3f} detik ({selisih/statistics.mean(A)*100:.1f}% lebih cepat)")
assert statistics.mean(B) < statistics.mean(A) and statistics.median(B) < statistics.median(A)
# uji sederhana: seluruh sampel B < seluruh sampel A (pemisahan sempurna)
assert max(B) < min(A)
print("PASS Ronde 3: versi B lebih cepat secara mean DAN median; max(B) < min(A) -> perbaikan meyakinkan.")
