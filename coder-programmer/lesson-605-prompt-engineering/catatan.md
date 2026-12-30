# Catatan 605 — Prompt Engineering untuk Developer

Tugas: klasifikasi sentimen ulasan → POSITIF/NEGATIF/NETRAL, satu kata label.
- `prompt-zero-shot.txt`: instruksi + format, tanpa contoh.
- `prompt-few-shot.txt`: instruksi sama + 3 contoh berlabel (satu per kelas).

Substitusi jujur: tidak ada LLM yang dipanggil. `main.py` mensimulasikan
keduanya dengan pengklasifikasi aturan: zero-shot hanya tahu kata kunci umum;
few-shot additionally "menyerap" kosakata/frasa dari contoh (puas, cepat,
kecewa, biasa saja...). Ini model mainan dari efek contoh, bukan pengukuran LLM.

Hasil nyata pada 5 ulasan uji buatan (lihat output run): few-shot lebih
konsisten — terutama kelas NETRAL ("biasa saja, sesuai harga") yang tanpa
contoh mudah meleset, dan kata "puas/kecewa" yang tidak ada di kosakata dasar.
Pelajaran yang berlaku umum: contoh menambatkan format keluaran (satu kata
label persis) sekaligus batas antar-kelas yang ambigu.

## Kuis
"Few-shot prompting berarti..."
Jawaban: idx1 — "Memberi beberapa contoh masukan dan keluaran di dalam prompt".
Alasan: contoh di dalam prompt menunjukkan pola tugas dan format jawaban
tanpa melatih ulang model; bukan menjalankan model berkali-kali, bukan soal
ukuran model, dan justru menambah konteks, bukan menghapusnya.
