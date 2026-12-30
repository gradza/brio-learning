# Lesson 593 — Tree dan Graph Dasar: BFS dan DFS

Track: Fondasi & Algoritma. Latihan: graph 7 kota dengan adjacency list,
fungsi BFS dan DFS dari kota yang sama, cetak kedua urutan, satu kalimat
mengapa hasilnya berbeda.

## Yang dikerjakan (`main.py`, stdlib-only)

Graph tak-berarah 7 kota (Jakarta, Bandung, Bogor, Semarang, Yogyakarta,
Surabaya, Sukabumi) sebagai adjacency list. `bfs()` memakai
`collections.deque` sebagai queue FIFO; `dfs()` rekursif (stack implisit).
Keduanya mulai dari Jakarta.

Hasil run:

- BFS: Jakarta -> Bandung -> Bogor -> Semarang -> Yogyakarta -> Sukabumi -> Surabaya
- DFS: Jakarta -> Bandung -> Semarang -> Surabaya -> Yogyakarta -> Bogor -> Sukabumi

Mengapa berbeda: BFS memakai queue sehingga semua tetangga sejarak sama
dikunjungi dulu (lapis demi lapis), sedangkan DFS menyelam mengikuti satu
jalur sampai ujung sebelum mundur.

Assert nyata: kedua urutan memuat tepat 7 kota sekali; pada BFS Bogor
(jarak 1) mendahului Semarang (jarak 2) dan Surabaya (jarak 3) terakhir;
pada DFS Surabaya dicapai sebelum Bogor; kedua urutan tidak sama.
Jalankan: `python3 main.py` → PASS.

## Kuis

"Struktur data utama yang membuat BFS mengunjungi node lapis demi lapis
adalah..." Pilihan: 0 Stack, 1 Queue, 2 Heap prioritas tertinggi,
3 Hash map tanpa urutan.

**Jawaban: indeks 1 — Queue.** Queue bersifat FIFO: node yang ditemukan
lebih dulu (jarak lebih dekat dari titik awal) dikeluarkan lebih dulu,
sehingga seluruh lapis jarak-k selesai sebelum lapis jarak-(k+1) dimulai.
Stack (LIFO) justru menghasilkan perilaku DFS yang mendalam.
