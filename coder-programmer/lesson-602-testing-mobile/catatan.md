# Catatan 602 — Testing Aplikasi Mobile: Unit, Widget, Integrasi

`main.py` berisi:
- Unit test: fungsi murni `email_valid` (regex), 6 kasus positif/negatif.
- Widget test (simulasi): kelas `TombolSapa` dengan `ketuk()` + `pump()`,
  memeriksa teks berubah "Ketuk saya" → "Halo! (1x)" → "Halo! (2x)".
- Pengukuran `time.perf_counter`, rata-rata per run dari 2000 ulangan.

Substitusi jujur: Flutter/emulator tidak dipakai. Widget test disimulasikan
sebagai objek Python, jadi beda waktu terukur kecil dan tidak mewakili
Flutter asli — di Flutter, widget test mem-pump pohon widget dan frame
(orde milidetik), unit test logika murni jauh lebih cepat (mikrodetik),
dan integration test di perangkat/emulator paling lambat (detik).
Piramida test: banyak unit, secukupnya widget, sedikit integrasi.

Angka waktu nyata dari run dicatat di laporan akhir (bervariasi per run).

## Kuis
"Widget test paling tepat digunakan untuk..."
Jawaban: idx1 — "Memeriksa tampilan dan interaksi satu bagian antarmuka".
Alasan: widget test merender satu widget/subpohon di lingkungan test dan
mensimulasikan ketukan/gulir, tanpa perangkat penuh. Perhitungan murni itu
ranah unit test; widget test tidak menggantikan pengujian manual/integrasi
dan tidak mengukur backend.
