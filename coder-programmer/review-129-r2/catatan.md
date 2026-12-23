# Review 129 ronde 2 — Kompilator/Interpreter/Runtime
| file | prediksi | hasil | tahap |
|---|---|---|---|
| a_sintaks | tak ada output | stdout kosong, SyntaxError | penerjemahan ke bytecode |
| b_runtime | "B: mulai" lalu error | persis itu, ZeroDivisionError | runtime |
| c_fungsi | aman; setelah # dihapus: output lalu error | persis itu | runtime saat dipanggil |
CPython menerjemahkan seluruh file ke bytecode dulu, baru VM mengeksekusi; traceback dibaca dari baris terakhir (jenis error) ke atas.
Kuis: sintaks terdeteksi saat diterjemahkan sebelum eksekusi; bagi-nol baru saat instruksi dijalankan pada data tertentu.
