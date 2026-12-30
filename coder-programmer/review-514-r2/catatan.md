# Review 514 r2 — Optimasi Algoritma (reviewId 392)

## Hipotesis & hasil ukur

Data: 300.000 skor acak, seed tetap 20261227, median 3× `time.perf_counter`. Hasil ketiga versi **identik persis** untuk semua k (di-assert di `main.py`).

| k | sort-penuh O(n log n), memori O(n) | heapq.nlargest O(n log k), memori O(k) | min-heap manual O(n log k), memori O(k) |
|---|---|---|---|
| 10 | 94,10 ms | **4,76 ms** | 12,36 ms |
| 1.000 | 97,12 ms | **8,05 ms** | 18,08 ms |
| 100.000 | **92,01 ms** | 316,52 ms | 136,37 ms |

Hipotesis terbukti: heap menang telak di k kecil, keunggulan hilang dan berbalik di k = n/3.

## Penjelasan: kapan keunggulan heap hilang + aturan praktis

Heap top-k unggul karena ia hanya memelihara k kandidat terbaik: tiap elemen cukup dibandingkan dengan minimum heap, sehingga biayanya O(n log k) dengan memori tambahan O(k), jauh di bawah sort penuh O(n log n) bermemori O(n) bila k ≪ n. Keunggulan itu menyusut seiring k membesar karena log k mendekati log n, makin banyak elemen yang benar-benar masuk dan mengocok heap, dan pada k = 100.000 dari n = 300.000 heap justru kalah (136–317 ms vs 92 ms) dari sort bawaan yang berjalan di C dengan konstanta sangat kecil. Konstanta implementasi juga nyata: `heapq.nlargest` tercepat di k kecil tetapi paling lambat di k besar, sedangkan heap manual di tengah — kompleksitas asimtotik sama, hasil ukur berbeda. Aturan praktisnya: pakai heap/`nlargest` bila k kecil terhadap n (patokan kasar k ≤ n/100, apalagi bila data berupa stream atau memori ketat), dan pakai sort penuh bila k mendekati n atau seluruh urutan memang dibutuhkan. Di wilayah abu-abu, jangan menebak dari notasi O — ukur dengan ukuran dan distribusi data yang representatif. Terakhir, pertimbangkan memori sebagai biaya tersendiri: heap O(k) bisa jadi satu-satunya pilihan layak saat n sangat besar walau waktunya setara.

## Kuis

Soal: algoritma A O(n²) tanpa struktur tambahan terasa cepat di n=50, sedangkan B O(n) dengan dict besar jauh lebih cepat di n=100.000 — mana yang dipilih?

**Jawaban benar: opsi indeks 1** — pilih berdasarkan ukuran nyata beban kerja: ukur pada n yang representatif (bukan n mainan), karena konstanta dan overhead struktur data mendominasi di n kecil sedangkan pertumbuhan asimtotik mendominasi di n besar; pertimbangkan juga biaya memori dict besar B. Notasi O saja tidak cukup untuk memutuskan.
