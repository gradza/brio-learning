"""476 r2: rollout optimasi biaya dengan guardrail SLO. Semua angka dihitung."""
import pathlib
HERE = pathlib.Path(__file__).parent
# (1) API 4 instance $480/bln, CPU puncak 45%, p95 180/300ms, error 0,1/0,5%.
# Rightsizing satu kelas turun hemat 25% = $120, TAPI bertahap + guardrail.
hemat_api = 480 * 0.25
# (2) Worker batch $200/bln kerja 02.00-04.00 (2 jam) tapi menyala 24 jam.
biaya_worker_baru = 200 * 2 / 24
hemat_worker = 200 - biaya_worker_baru
# (3) Snapshot 800GB $64/bln, retensi wajib 90 hari: pindah ke arsip (1/4 harga)
# untuk salinan dalam retensi, hapus yang lewat 90 hari. Asumsi dinyatakan eksplisit.
biaya_snapshot_baru = 64 / 4
hemat_snapshot = 64 - biaya_snapshot_baru
total_hemat = hemat_api + hemat_worker + hemat_snapshot
assert hemat_api == 120 and abs(hemat_worker - 183.33) < 0.01 and hemat_snapshot == 48
assert abs(total_hemat - 351.33) < 0.01
baris = [
    ("API produksi", "rightsizing 1 kelas turun, bertahap", hemat_api,
     "p95 naik mendekati SLO 300ms", "p95 < 240ms & error < 0,25%; rollback bila p95 >= 270ms 10 mnt"),
    ("Worker batch", "jadwalkan 02.00-04.00 saja", hemat_worker,
     "job telat bila jadwal meleset", "job selesai < 04.30; nyalakan manual bila gagal 1x"),
    ("Snapshot lama", "lifecycle: arsip <=90 hari, hapus >90 hari", hemat_snapshot,
     "restore arsip lebih lambat", "uji restore 1 salinan/bulan; retensi 90 hari tetap"),
]
for nama, aksi, hemat, risiko, guard in baris:
    print(f"{nama}: {aksi} | hemat ${hemat:.2f}/bln | risiko: {risiko} | guardrail: {guard}")
rollout = [
    "Tahap 1: rightsizing 1 dari 4 instance, amati 24 jam (termasuk jam puncak)",
    "Tahap 2: lanjut ke 2 instance bila p95 < 240ms dan error < 0,25%",
    "Tahap 3: semua instance; berhenti/rollback bila guardrail terlampaui",
    "Worker & snapshot jalan paralel (risiko rendah, tidak menyentuh jalur request)",
]
# Headroom puncak: CPU puncak 45% di kelas sekarang; kelas turun ~25% kapasitas
# -> utilisasi puncak naik ke ~60%, masih di bawah 70% ambang aman yang ditetapkan.
cpu_puncak_baru = 45 / 0.75
assert abs(cpu_puncak_baru - 60) < 0.01 and cpu_puncak_baru < 70
dok = "# Optimasi biaya + guardrail\n\n" + "\n".join(
    f"- {n}: {a}, hemat ${h:.2f}/bln, risiko {r}, guardrail {g}" for n, a, h, r, g in baris)
dok += "\n\nRollout:\n" + "\n".join("- " + r for r in rollout)
dok += f"\n\nTotal hemat ~${total_hemat:.2f}/bulan. SLO aman karena perubahan API bertahap"
dok += f" dengan headroom CPU puncak ~{cpu_puncak_baru:.0f}% dan rollback berambang jelas.\n"
(HERE / "optimasi-biaya.md").write_text(dok)
print(f"total hemat ${total_hemat:.2f}/bulan; CPU puncak sesudah rightsizing ~{cpu_puncak_baru:.0f}%")
print("476 r2 OK")
