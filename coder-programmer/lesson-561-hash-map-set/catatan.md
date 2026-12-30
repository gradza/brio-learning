# 561 Hash Map dan Set
## Konsep (kata sendiri)
Array tak terurut memaksa pindai O(n). Set menjawab "sudah ada?" dan Map menyimpan kunci->nilai; keduanya hash kunci ke alamat sehingga lookup/insert/delete rata-rata O(1), dengan biaya memori ekstra dan collision membuat O(1) bukan jaminan mutlak. Set untuk keanggotaan/duplikat, Map untuk frekuensi/stok per kunci.
## Latihan & uji
`main.js`: firstDuplicate memakai Set (kasus [2,5,1,2,3]->2, [1,2,3]->null, []->null) + frekuensi Map. Kompleksitas: O(n) waktu karena tiap elemen sekali dengan lookup O(1) rata-rata, O(n) ruang.
## Refleksi
Pola pemicu: pencarian berulang, frekuensi, grouping, deteksi duplikat -> hash; urutan penting -> array.
## Kuis
"Kompleksitas rata-rata mencari kunci di hash map?" Jawaban: **O(1)** (indeks 1). Alasan: hash langsung ke bucket, bukan pindai; collision hanya kasus terburuk.
## Catatan jujur
Node asli, tanpa simulasi.
