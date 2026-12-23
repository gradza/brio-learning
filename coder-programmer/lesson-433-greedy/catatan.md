# 433 Algoritma Greedy
- Greedy mengambil pilihan lokal terbaik tanpa meninjau ulang; benar hanya bila ada sifat pilihan greedy + sub-struktur optimal (mis. interval scheduling: selesai paling awal).
- Koin [1,3,4] target 6: greedy 4+1+1 (3 koin), optimal 3+3 (2 koin). Uji 1..12 vs DP/brute-force: target 6 dan 10 yang gagal (10: 4+4+1+1 vs 4+3+3).
- Kuis: mengapa 4+1+1 belum optimal? Karena 3+3 memakai dua koin, pilihan lokal terbesar menghasilkan tiga koin.
