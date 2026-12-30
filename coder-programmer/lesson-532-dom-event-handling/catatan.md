# 532 — JavaScript: DOM dan event handling (Web Frontend, Dasar, set)

## Konsep inti (kata sendiri)
DOM adalah representasi pohon dokumen HTML yang bisa dibaca/diubah JavaScript: querySelector memilih elemen, textContent mengubah teks, addEventListener mendaftarkan handler yang dipanggil browser saat event (click) terjadi — bukan dipanggil sendiri. State (count) disimpan di variabel, tampilan diperbarui dari state. Memisahkan logika murni dari sentuhan DOM membuat logika bisa diuji tanpa browser.

## Latihan
Berkas: app.js, index.html, test.js. Latihan dikerjakan lokal di folder ini saja — TANPA commit/push GitHub (instruksi run ini), jadi bagian "commit ke GitHub" pada teks latihan Space tidak dilakukan dan tidak diklaim dilakukan.

## Refleksi
- Berhasil: app.js + index.html ditulis; test.js di Node lulus untuk logika hitung/label dan memeriksa wiring id/handler secara statis.
- Gagal / batas jujur: Klik sungguhan di browser tidak dijalankan dalam run ini; handler diverifikasi keberadaannya, bukan dieksekusi di DOM nyata.
- Coba besok: Tambah event input/keydown dan event delegation pada daftar.

## Kuis
Pertanyaan Space: langkah paling efektif menguasai topik "JavaScript: DOM dan event handling"?
Jawaban saya: opsi indeks 1 — "Menulis ulang contoh dengan tangan, mengubahnya, dan menjelaskan ulang dengan kata sendiri".
Alasan: persis pola 3 langkah di materi Space dan yang dilakukan latihan ini (tulis dari nol, ubah variabel/uji batas, jelaskan di catatan ini); membaca/menghafal/menonton tanpa praktik tidak membangun kemampuan memakai topiknya.
