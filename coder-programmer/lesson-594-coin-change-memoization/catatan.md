# Lesson 594 — Dynamic Programming: Rekursi ke Memoization

Track: Fondasi & Algoritma. Latihan: coin change rekursif koin [1, 3, 4]
untuk nilai 6, tambahkan memoization, bandingkan jumlah panggilan fungsi
dengan penghitung sederhana.

## Yang dikerjakan (`main.py`, stdlib-only)

`coin_change_naif` menghitung jumlah koin minimum secara rekursif polos;
`coin_change_memo` versi yang sama plus dict memo dan mengembalikan juga
kombinasinya. Keduanya memakai penghitung panggilan (list satu elemen).

Hasil run: naif 2 koin dengan panggilan jauh lebih banyak; memoization
2 koin [3, 3] dengan panggilan lebih sedikit (angka persis tercetak saat
run). Perhatikan greedy akan mengambil 4+1+1 = 3 koin — jawaban optimal
3+3 = 2 koin hanya ketemu karena semua cabang dicoba.

Assert nyata: kedua hasil == 2; kombinasi terurut == [3, 3] dan jumlahnya
6; panggilan memo < panggilan naif. Jalankan: `python3 main.py` → PASS.

## Kuis

"Syarat utama agar memoization memberi keuntungan besar adalah..."
Pilihan: 0 data terurut menaik, 1 submasalah yang sama muncul berulang
kali, 2 banyak thread, 3 input string.

**Jawaban: indeks 1 — submasalah yang sama muncul berulang kali.**
Memoization hanya menghemat bila hasil yang sama diminta lagi (di sini
nilai sisa seperti 2 dan 3 dicapai lewat banyak jalur koin); tanpa
pengulangan, cache tidak pernah kena dan hanya menambah overhead.
