# 544 — Design pattern yang paling sering dipakai (System Design & Karier, Dasar, set)

## Konsep inti (kata sendiri)
Design pattern adalah solusi bernama untuk masalah berulang, bukan tujuan: Factory memusatkan pembuatan objek di balik satu pintu; Strategy membuat algoritma (diskon) bisa ditukar tanpa mengubah pemanggil; Observer memisahkan penerbit perubahan dari pendengarnya (pola di balik event/UI). Pakai saat masalahnya nyata — pola berlebih untuk kode kecil justru mengaburkan (over-engineering).

## Latihan
Berkas: main.py. Latihan dikerjakan lokal di folder ini saja — TANPA commit/push GitHub (instruksi run ini), jadi bagian "commit ke GitHub" pada teks latihan Space tidak dilakukan dan tidak diklaim dilakukan.

## Refleksi
- Berhasil: Ketiga pola bekerja dan teruji: factory memilih class, strategy menukar diskon, observer memberi tahu dua pendengar.
- Gagal / batas jujur: Contoh mini; di sistem nyata pola ini berinteraksi dengan DI/container dan siklus hidup objek yang belum dibahas.
- Coba besok: Kenali pola di kode yang sudah ada (mis. middleware 533 = decorator/chain).

## Kuis
Pertanyaan Space: langkah paling efektif menguasai topik "Design pattern yang paling sering dipakai"?
Jawaban saya: opsi indeks 1 — "Menulis ulang contoh dengan tangan, mengubahnya, dan menjelaskan ulang dengan kata sendiri".
Alasan: persis pola 3 langkah di materi Space dan yang dilakukan latihan ini (tulis dari nol, ubah variabel/uji batas, jelaskan di catatan ini); membaca/menghafal/menonton tanpa praktik tidak membangun kemampuan memakai topiknya.
