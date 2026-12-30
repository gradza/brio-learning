# Review 514 r3 — Prefix sum (reviewId 397)

## Prediksi (dicatat sebelum kesimpulan)

Dengan 60.000 angka dan 1.500 query rentang acak, cara naif mengulang penjumlahan
rata-rata ±20.000 elemen per query (±30 juta penjumlahan), sedangkan prefix sum membayar
satu kali bangun 60.000 langkah lalu tiap query O(1) — jadi prefix diprediksi menang
jauh (puluhan kali) walau biaya bangunnya ikut dihitung. Sebaliknya untuk hanya 5 query,
biaya bangun prefix (±60.000 langkah) tidak tertutup oleh 5 query O(1), jadi naif
diprediksi menang. Memori prefix kira-kira sebesar data itu sendiri (satu list tambahan
sepanjang n+1).

## Hasil ukur (`main.py`, seed 42, median 3× `perf_counter`)

- Verifikasi: 20 query pertama naif == prefix (assert), contoh hasil
  `[1588429, 669192, 296285, 1117417, 977601]`.
- 1.500 query: naif median **222,0 ms**, prefix termasuk bangun median **5,8 ms**
  → prefix ±**38,5× lebih cepat**. Prediksi terbukti.
- Memori `sys.getsizeof`: data 499.960 B, prefix 480.064 B (±0,96× data; angka ini
  ukuran list-nya saja, belum objek `int` di dalamnya).
- 5 query: naif median **0,66 ms**, prefix termasuk bangun **5,01 ms** → naif menang
  ±7,6×. Prediksi terbukti.

## Kesimpulan

Prefix sum layak bila data relatif statis dan query rentangnya banyak: biaya bangun O(n)
dan memori tambahan O(n) terbayar oleh query O(1) yang berulang, seperti terlihat pada
1.500 query yang 38,5× lebih cepat. Cara naif lebih masuk akal bila query sedikit
(5 query: naif 0,66 ms vs 5,01 ms) atau rentangnya pendek, karena tidak ada biaya bangun
dan tidak ada memori ekstra. Titik impasnya kira-kira saat jumlah elemen yang akan
dijumlahkan naif (query × panjang rentang rata-rata) melewati biaya bangun n. Bila data
sering berubah, prefix sum menjadi rapuh: satu perubahan nilai memaksa bangun ulang O(n)
atau membuat semua prefix sesudahnya basi, jadi struktur seperti Fenwick tree/segment
tree (update dan query O(log n)) lebih tepat. Jadi pilihannya bukan "prefix selalu
lebih cepat", melainkan menukar memori + biaya bangun + kekakuan terhadap perubahan
dengan query yang murah — untung hanya bila pola pakainya memang banyak query di atas
data yang jarang berubah.

## Kuis

Soal: program berjalan 10 detik; profiling menunjukkan sorting hanya 0,5 detik dan
sisanya parse file. Sorting dipercepat 10× — berapa lama program sekarang?

**Jawaban benar: opsi indeks 1** — ±**9,55 detik**: sorting turun dari 0,5 ke 0,05 detik
(menghemat 0,45 detik), tetapi bottleneck sebenarnya adalah parse file ±9,5 detik yang
tidak disentuh, jadi totalnya 9,5 + 0,05 = 9,55 detik, bukan 1 detik. Ini hukum Amdahl:
mempercepat bagian kecil yang bukan bottleneck hampir tidak menggerakkan total.
