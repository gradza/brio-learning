# 577 — Sorting dan Binary Search untuk Mencari Data Cepat
Track: Fondasi & Algoritma | 26 Des 2026

## Konsep (kata sendiri)
Sorting mengurutkan data; setelah terurut, binary search memeriksa elemen tengah dan membuang separuh ruang pencarian tiap langkah (target lebih besar -> buang kiri, lebih kecil -> buang kanan). 1.024 elemen cukup ~11 pemeriksaan, bukan 1.024. Syarat mutlak: data terurut dengan kriteria yang sama dengan pencarian — di latihan ini kubuktikan data acak [10,2,30,4,50] membuat pencarian 4 gagal padahal 4 ada. Kesalahan klasik: batas kiri/kanan dan off-by-one; kupakai pola kiri<=kanan, tengah=(kiri+kanan)//2.

## Latihan & uji
main.py: binary_search mengembalikan (indeks, langkah); diuji daftar kosong, satu elemen (ketemu/tidak), target di awal, di akhir, tidak ada, 1.024 elemen (langkah <= 11), pencarian nama setelah sorted(), dan kegagalan pada data tak terurut. Semua assert lulus saat dijalankan.

## Kuis
Q: Apa syarat utama agar binary search menghasilkan jawaban yang benar?
A: Data harus sudah terurut. Alasan: logika membuang separuh hanya valid bila urutan menjamin target tidak ada di separuh yang dibuang.

## Refleksi
Menghitung langkah nyata (bukan hanya indeks) membuat keuntungan logaritmik terasa konkret. Sorting ada biayanya, jadi binary search paling untung bila data dicari berulang kali.

## Catatan jujur
Python stdlib saja, tanpa simulasi/pengganti — ini implementasi aslinya. Tanpa commit GitHub (lokal saja).
