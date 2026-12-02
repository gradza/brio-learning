"""L33 Review 2 — "Pembersih Data dan Analisis Teks".
Kalimat: 'Belajar ARRAY dan String itu seru, array menyimpan banyak data dan
string mengolah teks' -> lowercase, split, 'array' muncul 2x, 11 kata unik
(setelah hapus duplikat & koma). Ganti 'string'->'teks', join -> kalimat baru
14 kata. Harga [12000,45000,8000,30000,25000,50000]: max 50000, min 8000,
total 170000, >20000 = [45000,30000,25000,50000], terurut
'8000 - 12000 - 25000 - 30000 - 45000 - 50000'. Semua assert lolos.
Kuis Review 2: string "apel,jeruk,mangga" -> array = split(',') (jawaban benar).
"""

# L33 Review 3 — "Penganalisis Kalimat & Filter Nilai".
# Kalimat 11 kata -> 11 kata unik (>= 3 huruf); terpanjang 'menyenangkan' (12),
# terpendek 'dan' (3); diurutkan berdasarkan panjang, dibalik, huruf besar,
# join(' - '). Nilai [55,78,92,88,61,95,73]: lulus 4 siswa (73 tidak lulus),
# tertinggi kedua 92.
# Kuis Review 3: buah[buah.length - 1] = elemen terakhir = 'pisang' (jawaban benar).
