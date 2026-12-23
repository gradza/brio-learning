# 497 — Bukti uji folder terpisah

| Skenario | Bukti | Tahap gagal | Lokasi hasil.txt |
|---|---|---|---|
| A hanya program_utama disalin | GAGAL ModuleNotFoundError: pesan | impor | tidak ada |
| B jalan dari cwd berbeda | SUKSES tapi salah tempat | - | cwd/output/hasil.txt (bukan folder program) |
| C folder output tidak ada | GAGAL FileNotFoundError | tulis berkas | tidak ada |
| B+C versi perbaikan | SUKSES | - | folder program/output/hasil.txt |
| A versi perbaikan | tetap GAGAL ModuleNotFoundError: pesan | impor | tidak ada (perbaikan path tidak menambal berkas hilang) |

Prediksi yang meleset: skenario B kuprediksi gagal FileNotFoundError, ternyata sukses tetapi hasil.txt mendarat di cwd/output karena path relatif diselesaikan terhadap cwd dan folder output kebetulan ada di sana — gagal diam-diam salah tempat lebih berbahaya daripada error keras.
