# Review 513 r2 — Kompilator / Interpreter / Runtime (reviewId 385)

## Prediksi vs hasil

| Berkas | Prediksi | Hasil nyata (`python3 main.py`) |
|---|---|---|
| A `if False: print(nama_belum_ada)` | `Mulai`, `Selesai`, exit 0 | exit 0, stdout `Mulai\nSelesai` |
| B `if False: print(` (tidak lengkap) | `SyntaxError`, `Mulai` tidak tercetak | exit ≠ 0, stdout kosong, `SyntaxError` di stderr |
| C `100/0` | `ZeroDivisionError` saat runtime | exit ≠ 0, `ZeroDivisionError`; versi fix mencetak `25.0`, `ditolak: pembagi tidak boleh 0`, `-50.0`, exit 0 |

## Penjelasan fase penerjemahan vs runtime

Python lebih dulu mem-parse dan mengompilasi seluruh berkas menjadi bytecode sebelum mengeksekusi baris pertama, sehingga syntax error di berkas B menggagalkan program sebelum `Mulai` sempat tercetak, walau baris rusak itu berada di cabang `if False`. Sebaliknya nama yang belum terdefinisi (A) dan pembagian dengan nol (C) adalah persoalan runtime: keduanya baru meledak bila barisnya benar-benar dieksekusi, jadi cabang mati di A aman dan C baru gagal saat operasi bagi dijalankan. Karena itu perbaikan C bukan mengubah sintaks, melainkan memeriksa pembagi saat runtime dan menolak 0 secara terkendali (`ValueError` yang ditangkap) tanpa crash. Singkatnya: kesalahan bentuk program ketahuan di fase penerjemahan untuk seluruh berkas, kesalahan nilai/nama ketahuan di fase runtime hanya pada jalur yang dilewati.

## Kuis

Soal: executable Windows x86-64 tidak jalan di Linux ARM, tetapi berkas `.py` yang sama bisa jalan — mengapa?

**Jawaban benar: opsi indeks 2** — kode mesin hasil kompilasi terikat arsitektur CPU dan OS (instruksi x86-64 + format/ABI Windows tidak dipahami prosesor ARM/Linux), sedangkan `.py` adalah teks sumber portabel yang diterjemahkan dan dijalankan oleh interpreter Python setempat yang memang dibangun untuk platform tersebut. Portabilitas `.py` bukan sihir: ia bergantung pada interpreter yang tersedia di mesin tujuan dan pada tidak adanya dependensi spesifik platform di dalam kodenya.
