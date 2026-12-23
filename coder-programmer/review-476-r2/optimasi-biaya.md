# Optimasi biaya + guardrail

- API produksi: rightsizing 1 kelas turun, bertahap, hemat $120.00/bln, risiko p95 naik mendekati SLO 300ms, guardrail p95 < 240ms & error < 0,25%; rollback bila p95 >= 270ms 10 mnt
- Worker batch: jadwalkan 02.00-04.00 saja, hemat $183.33/bln, risiko job telat bila jadwal meleset, guardrail job selesai < 04.30; nyalakan manual bila gagal 1x
- Snapshot lama: lifecycle: arsip <=90 hari, hapus >90 hari, hemat $48.00/bln, risiko restore arsip lebih lambat, guardrail uji restore 1 salinan/bulan; retensi 90 hari tetap

Rollout:
- Tahap 1: rightsizing 1 dari 4 instance, amati 24 jam (termasuk jam puncak)
- Tahap 2: lanjut ke 2 instance bila p95 < 240ms dan error < 0,25%
- Tahap 3: semua instance; berhenti/rollback bila guardrail terlampaui
- Worker & snapshot jalan paralel (risiko rendah, tidak menyentuh jalur request)

Total hemat ~$351.33/bulan. SLO aman karena perubahan API bertahap dengan headroom CPU puncak ~60% dan rollback berambang jelas.
