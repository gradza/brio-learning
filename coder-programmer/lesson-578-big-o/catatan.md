# 578 — Big-O: Membaca Biaya Algoritma Tanpa Menebak
Track: Fondasi & Algoritma | 26 Des 2026

## Konsep (kata sendiri)
Big-O menggambarkan pertumbuhan waktu/memori saat n membesar, bukan milidetik persis. O(1) akses indeks/dict, O(log n) binary search, O(n) satu loop, O(n log n) sorting perbandingan, O(n^2) semua pasangan. n naik 100x (100->10.000): kerja O(n) naik 100x, O(n^2) naik ~10.000x — itulah kenapa kode terasa cepat di data contoh bisa runtuh di produksi. Analisis: cari loop terdalam, abaikan konstanta dan suku kecil.

## Latihan & uji
main.py menghitung operasi nyata lima pola (loop, pasangan bersarang, binary search, dict, sorting) pada n=100/1.000/10.000 dan meng-assert rasio pertumbuhannya, plus catatan best-case any() berhenti dini. Alasan satu kalimat per pola tertulis di komentar kode.

## Kuis
Q: Loop bersarang memeriksa semua pasangan dari n elemen. Kompleksitasnya?
A: O(n kuadrat). Alasan: jumlah pasangan ~n(n-1)/2, suku dominannya n^2.

## Refleksi
Mengukur hitungan operasi membuat Big-O berhenti jadi hafalan: rasio 100x vs 10.000x terlihat langsung di angka.

## Catatan jujur
Hitungan sorting adalah model n log2 n (bukan instrumentasi sorted() Python), dinyatakan di kode. Sisanya dihitung nyata. Stdlib saja, lokal, tanpa commit GitHub.
