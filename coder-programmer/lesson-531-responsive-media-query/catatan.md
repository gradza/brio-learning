# 531 — Responsive design dan media query (Web Frontend, Dasar, set)

## Konsep inti (kata sendiri)
Responsive design: layout menyesuaikan lebar layar, bukan memaksa satu ukuran. Fondasinya meta viewport (tanpa itu HP me-render seperti desktop lalu mengecilkan), satuan fleksibel (fr, %, rem), dan media query @media (max-width:...) yang menimpa aturan dasar di breakpoint tertentu. Pendekatan desktop-first di sini: 3 kolom -> 2 di <=900px -> 1 di <=560px; mobile-first kebalikannya (min-width).

## Latihan
Berkas: index.html, main.py. Latihan dikerjakan lokal di folder ini saja — TANPA commit/push GitHub (instruksi run ini), jadi bagian "commit ke GitHub" pada teks latihan Space tidak dilakukan dan tidak diklaim dilakukan.

## Refleksi
- Berhasil: HTML+CSS ditulis dan harness memverifikasi viewport, kedua media query, dan pemetaan lebar->kolom di 5 lebar termasuk tepat di breakpoint.
- Gagal / batas jujur: Tidak ada rendering browser visual dalam run ini; yang diverifikasi struktur CSS + logika breakpoint, bukan tampilan piksel. Itu batas jujurnya.
- Coba besok: Uji di browser sungguhan dengan device toolbar dan coba container query.

## Kuis
Pertanyaan Space: langkah paling efektif menguasai topik "Responsive design dan media query"?
Jawaban saya: opsi indeks 1 — "Menulis ulang contoh dengan tangan, mengubahnya, dan menjelaskan ulang dengan kata sendiri".
Alasan: persis pola 3 langkah di materi Space dan yang dilakukan latihan ini (tulis dari nol, ubah variabel/uji batas, jelaskan di catatan ini); membaca/menghafal/menonton tanpa praktik tidak membangun kemampuan memakai topiknya.
