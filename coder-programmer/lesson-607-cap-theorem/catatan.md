# Catatan 607 — Konsistensi Data dan CAP Theorem

CAP: saat partisi jaringan (P) terjadi — dan di sistem terdistribusi itu
pasti sesekali terjadi — kita harus memilih Konsistensi (C) atau
Ketersediaan (A) untuk tiap fitur. Tanpa partisi, keduanya bisa didapat.

Tabel keputusan (dampak ke pengguna saat partisi):

| Fitur | Pilihan | Perilaku saat partisi | Alasan dampak pengguna |
|---|---|---|---|
| Pembayaran / saldo | CP | Sisi terisolasi menolak transaksi | Saldo dobel/negatif = kerugian uang nyata; error "coba lagi" jauh lebih murah |
| Daftar teman | AP | Tambah teman diterima di kedua sisi, digabung sesudahnya | Teman muncul terlambat beberapa menit tidak merugikan; menolak menambah teman terasa rusak |
| Jumlah suka | AP | Hitungan lokal beda sesaat, konvergen saat sembuh | Angka suka meleset sementara tidak ada yang dirugikan; tombol suka harus selalu merespons |

`main.py` mensimulasikan: CP menolak tarik 80 di node terisolasi (mencegah
total keluar 160 dari saldo 100), AP menerima 3+5 suka di dua sisi lalu
konvergen ke 8 setelah partisi sembuh (eventual consistency).

## Kuis
"Saat partisi jaringan terjadi, sistem CP akan mengorbankan..."
Jawaban: idx0 — "Ketersediaan, demi menjaga konsistensi data".
Alasan: CP memilih menolak/menunda permintaan di sisi yang tidak bisa
memastikan data terbaru, agar tidak ada dua versi kebenaran; yang dikorbankan
bukan keamanan kata sandi, ukuran database, atau kecepatan mengetik.
