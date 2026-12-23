# 497 — Tabel prediksi (ditulis sebelum uji)

| Skenario | Prediksi hasil | Prediksi tahap gagal | Prediksi lokasi hasil.txt |
|---|---|---|---|
| A: hanya program_utama.py disalin (pesan.py tidak ikut) | Gagal total | Impor `pesan` | Tidak ada hasil.txt |
| B: jalan dari cwd berbeda (output/ ada di cwd dan di folder program) | Gagal FileNotFoundError | Tulis berkas | Tidak ada hasil.txt |
| C: folder output/ tidak ada (cwd = folder program) | Gagal FileNotFoundError | Tulis berkas | Tidak ada hasil.txt |
